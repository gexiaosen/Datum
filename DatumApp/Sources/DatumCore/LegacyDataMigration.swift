import Foundation
import SQLite3

/// 从旧 Selected 品牌迁移到 Datum。
///
/// 只在 App 首次启动、没有通过 `DATUM_DATA_DIR` 显式指定数据目录、
/// 且新库尚不存在时触发；旧目录保持原样，不做移动或删除。
public enum LegacyDataMigration {
    public static let legacyDataDir = NSHomeDirectory() + "/Library/Application Support/Selected"
    public static let legacyDefaultsDomain = "com.selected.eod-screener"

    private static let defaultsMarkerKey = "datum.legacyMigration.v1"

    public enum MigrationError: LocalizedError {
        case openDatabase(String)
        case backupFailed(String)

        public var errorDescription: String? {
            switch self {
            case .openDatabase(let message): return "打开旧数据库失败：\(message)"
            case .backupFailed(let message): return "复制旧数据库失败：\(message)"
            }
        }
    }

    /// App 启动入口：迁移数据库、历史缓存目录与用户偏好。
    /// 失败只记日志，不阻断启动（旧数据保持完整，留给下次重试）。
    public static func migrateAtLaunchIfNeeded() {
        let env = ProcessInfo.processInfo.environment["DATUM_DATA_DIR"]
        guard env == nil || env?.isEmpty == true else { return }

        let resolved = DataDirectory.resolve()
        guard resolved == NSHomeDirectory() + "/Library/Application Support/Datum" else { return }

        do {
            if try migrateDatabaseIfNeeded(legacyDir: legacyDataDir, newDir: resolved) {
                NSLog("[NOTICE] [Datum] 已从旧 Selected 数据目录迁移：%@ → %@", legacyDataDir, resolved)
            }
        } catch {
            NSLog("[ERROR] [Datum] 旧 Selected 数据库迁移失败：%@", error.localizedDescription)
        }
        migratePreferencesIfNeeded()
    }

    /// 复制旧数据库到新目录；新目录已有主库时不覆盖。
    /// 返回是否发生了迁移。供启动流程与单元测试共用。
    @discardableResult
    public static func migrateDatabaseIfNeeded(legacyDir: String, newDir: String) throws -> Bool {
        let fm = FileManager.default
        let legacyMain = legacyDir + "/selected.sqlite3"
        guard fm.fileExists(atPath: legacyMain) else { return false }

        let newMain = newDir + "/datum.sqlite3"
        guard !fm.fileExists(atPath: newMain) else { return false }

        try fm.createDirectory(atPath: newDir, withIntermediateDirectories: true)
        try copySQLiteDatabase(from: legacyMain, to: newMain)

        let legacyHistory = legacyDir + "/history.sqlite3"
        let newHistory = newDir + "/history.sqlite3"
        if fm.fileExists(atPath: legacyHistory), !fm.fileExists(atPath: newHistory) {
            do {
                try copySQLiteDatabase(from: legacyHistory, to: newHistory)
            } catch {
                // 日K缓存可重新下载，迁移失败不阻断主库首次启动
                NSLog("[ERROR] [Datum] 旧日K缓存迁移失败：%@", error.localizedDescription)
            }
        }

        // 证券列表等小缓存也一并带走（没有也不影响启动）。
        let legacyCache = legacyDir + "/cache"
        let newCache = newDir + "/cache"
        if fm.fileExists(atPath: legacyCache), !fm.fileExists(atPath: newCache) {
            try? fm.copyItem(atPath: legacyCache, toPath: newCache)
        }
        return true
    }

    /// 把旧 bundle id 下的用户偏好迁到新的 Datum 域。
    /// 只补新域里没有的键，不覆盖新版本已经写入的设置；Sparkle 状态不复制。
    public static func migratePreferencesIfNeeded(
        legacyDomain: String = legacyDefaultsDomain,
        legacyPlistPath: String? = nil,
        into defaults: UserDefaults = .standard
    ) {
        guard !defaults.bool(forKey: defaultsMarkerKey) else { return }
        let path = legacyPlistPath ?? NSHomeDirectory() + "/Library/Preferences/\(legacyDomain).plist"
        if let data = FileManager.default.contents(atPath: path),
           let plist = try? PropertyListSerialization.propertyList(from: data, format: nil) as? [String: Any] {
            for (key, value) in plist {
                if key.hasPrefix("com.apple.") || key.hasPrefix("SU") { continue }
                let newKey: String
                if key.hasPrefix("selected.") {
                    newKey = "datum." + key.dropFirst("selected.".count)
                } else {
                    newKey = key
                }
                if defaults.object(forKey: newKey) == nil {
                    defaults.set(value, forKey: newKey)
                }
            }
        }
        defaults.set(true, forKey: defaultsMarkerKey)
    }

    // MARK: - SQLite 复制

    /// 通过 SQLite Online Backup API 复制数据库，自动包含旧库 WAL 中尚未合并的数据；
    /// 先写到 `<target>.migrating` 再原子替换，失败不留下半成品新库。
    private static func copySQLiteDatabase(from sourcePath: String, to targetPath: String) throws {
        let fm = FileManager.default
        let stageDir = NSTemporaryDirectory() + "datum-migration-\(UUID().uuidString)"
        try fm.createDirectory(atPath: stageDir, withIntermediateDirectories: true)
        defer { try? fm.removeItem(atPath: stageDir) }

        let stagedSource = stageDir + "/source.sqlite3"
        try fm.copyItem(atPath: sourcePath, toPath: stagedSource)
        // WAL 一并复制，-shm 不复制：让 SQLite 打开暂存副本时按 WAL 自行重建索引。
        if fm.fileExists(atPath: sourcePath + "-wal") {
            try fm.copyItem(atPath: sourcePath + "-wal", toPath: stagedSource + "-wal")
        }

        let tempTarget = targetPath + ".migrating"
        if fm.fileExists(atPath: tempTarget) {
            try? fm.removeItem(atPath: tempTarget)
        }
        defer { try? fm.removeItem(atPath: tempTarget) }

        var src: OpaquePointer?
        let srcRC = sqlite3_open_v2(stagedSource, &src, SQLITE_OPEN_READWRITE, nil)
        guard srcRC == SQLITE_OK, let source = src else {
            let message = src != nil ? String(cString: sqlite3_errmsg(src)) : String(cString: sqlite3_errstr(srcRC))
            if let db = src { sqlite3_close(db) }
            throw MigrationError.openDatabase(message)
        }
        defer {
            if let db = src { sqlite3_close(db); src = nil }
        }

        var dst: OpaquePointer?
        let dstRC = sqlite3_open_v2(tempTarget, &dst, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE, nil)
        guard dstRC == SQLITE_OK, let target = dst else {
            let message = dst != nil ? String(cString: sqlite3_errmsg(dst)) : String(cString: sqlite3_errstr(dstRC))
            if let db = dst { sqlite3_close(db) }
            throw MigrationError.openDatabase(message)
        }
        defer {
            if let db = dst { sqlite3_close(db); dst = nil }
        }

        sqlite3_busy_timeout(source, 30_000)
        sqlite3_busy_timeout(target, 30_000)

        guard let backup = sqlite3_backup_init(target, "main", source, "main") else {
            throw MigrationError.backupFailed(String(cString: sqlite3_errmsg(target)))
        }
        let stepRC = sqlite3_backup_step(backup, -1)
        let finishRC = sqlite3_backup_finish(backup)
        guard stepRC == SQLITE_DONE, finishRC == SQLITE_OK else {
            throw MigrationError.backupFailed(String(cString: sqlite3_errmsg(target)))
        }

        sqlite3_close(target)
        dst = nil
        sqlite3_close(source)
        src = nil

        if fm.fileExists(atPath: targetPath) {
            try? fm.removeItem(atPath: targetPath)
        }
        try fm.moveItem(atPath: tempTarget, toPath: targetPath)
    }
}