import XCTest
import SQLite3
@testable import DatumCore

final class LegacyDataMigrationTests: XCTestCase {
    private var root: String!

    override func setUpWithError() throws {
        root = NSTemporaryDirectory() + "DatumLegacyMigrationTests-\(UUID().uuidString)"
        try FileManager.default.createDirectory(atPath: root, withIntermediateDirectories: true)
    }

    override func tearDownWithError() throws {
        if let root { try? FileManager.default.removeItem(atPath: root) }
    }

    private func makeDB(path: String, value: Int) throws {
        try FileManager.default.createDirectory(
            atPath: (path as NSString).deletingLastPathComponent,
            withIntermediateDirectories: true)
        var db: OpaquePointer?
        XCTAssertEqual(sqlite3_open_v2(path, &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE, nil), SQLITE_OK)
        guard let db else { return XCTFail("open failed") }
        let sql = "PRAGMA journal_mode=WAL; CREATE TABLE IF NOT EXISTS t(v INTEGER); INSERT INTO t VALUES (\(value));"
        XCTAssertEqual(sqlite3_exec(db, sql, nil, nil, nil), SQLITE_OK)
        sqlite3_close(db)
    }

    private func readValue(path: String) throws -> Int {
        var db: OpaquePointer?
        XCTAssertEqual(sqlite3_open_v2(path, &db, SQLITE_OPEN_READWRITE, nil), SQLITE_OK)
        guard let db else { throw NSError(domain: "test", code: 1) }
        defer { sqlite3_close(db) }
        var stmt: OpaquePointer?
        XCTAssertEqual(sqlite3_prepare_v2(db, "SELECT v FROM t ORDER BY rowid DESC LIMIT 1", -1, &stmt, nil), SQLITE_OK)
        defer { sqlite3_finalize(stmt) }
        XCTAssertEqual(sqlite3_step(stmt), SQLITE_ROW)
        return Int(sqlite3_column_int(stmt, 0))
    }

    func testMigratesMainAndHistoryDatabases() throws {
        let legacyDir = root + "/Selected"
        let newDir = root + "/Datum"
        try makeDB(path: legacyDir + "/selected.sqlite3", value: 42)
        try makeDB(path: legacyDir + "/history.sqlite3", value: 7)

        let migrated = try LegacyDataMigration.migrateDatabaseIfNeeded(legacyDir: legacyDir, newDir: newDir)

        XCTAssertTrue(migrated)
        XCTAssertTrue(FileManager.default.fileExists(atPath: newDir + "/datum.sqlite3"))
        XCTAssertTrue(FileManager.default.fileExists(atPath: newDir + "/history.sqlite3"))
        XCTAssertEqual(try readValue(path: newDir + "/datum.sqlite3"), 42)
        XCTAssertEqual(try readValue(path: newDir + "/history.sqlite3"), 7)
        // 旧目录保持原样
        XCTAssertEqual(try readValue(path: legacyDir + "/selected.sqlite3"), 42)
        XCTAssertTrue(FileManager.default.fileExists(atPath: legacyDir + "/selected.sqlite3"))
    }

    func testDoesNotOverwriteExistingNewDatabase() throws {
        let legacyDir = root + "/Selected"
        let newDir = root + "/Datum"
        try makeDB(path: legacyDir + "/selected.sqlite3", value: 1)
        try makeDB(path: newDir + "/datum.sqlite3", value: 2)

        let migrated = try LegacyDataMigration.migrateDatabaseIfNeeded(legacyDir: legacyDir, newDir: newDir)

        XCTAssertFalse(migrated)
        XCTAssertEqual(try readValue(path: newDir + "/datum.sqlite3"), 2)
    }

    func testNoLegacyDatabaseLeavesNewDirectoryUntouched() throws {
        let legacyDir = root + "/Selected"
        let newDir = root + "/Datum"
        try FileManager.default.createDirectory(atPath: legacyDir, withIntermediateDirectories: true)

        let migrated = try LegacyDataMigration.migrateDatabaseIfNeeded(legacyDir: legacyDir, newDir: newDir)

        XCTAssertFalse(migrated)
        XCTAssertFalse(FileManager.default.fileExists(atPath: newDir + "/datum.sqlite3"))
    }
}