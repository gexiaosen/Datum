import XCTest
@testable import DatumCore

/// 腾讯日/周/月线解析：第 9 字段是**万元**成交额，必须 ×10000 换成元。
final class KLineServiceKLineTests: XCTestCase {

    func testParseTencentKLinesReadsAmountInWanYuan() throws {
        // 真实 newfqkline 行（600519 2026-10-29 / 前一行缺额字段）
        let lines: [[Any]] = [
            ["2026-10-29", "1349.99", "1354.00", "1356.00", "1330.01",
             "42992.00", [String: Any](), "0.34", "579798.03", ""],
            ["2026-10-30", "1363.00", "1361.69", "1363.00", "1352.98", "5409"],
        ]
        let items = KLineService.parseTencentKLines(lines)
        XCTAssertEqual(items.count, 2)
        XCTAssertEqual(items[0].volume, 42992)
        XCTAssertEqual(items[0].amount, 5_797_980_300, accuracy: 0.5, "万元 → 元")
        XCTAssertEqual(items[1].amount, 0, "缺第 9 字段 → 成交额回落 0")
    }

    func testParseTencentKLinesSkipsBadRows() {
        let lines: [[Any]] = [
            ["2026-10-30", "0", "0", "0", "0", "1"],
            ["bad"],
        ]
        XCTAssertTrue(KLineService.parseTencentKLines(lines).isEmpty)
    }

    // MARK: - 年K（腾讯主源）与东财瞬断重试（离线 URLProtocol 拦截）

    private final class KLineMockProtocol: URLProtocol {
        nonisolated(unsafe) static var responder: ((URL) -> (Int, Data, Error?))?
        nonisolated(unsafe) static var hitCounts: [String: Int] = [:]

        override class func canInit(with request: URLRequest) -> Bool { true }
        override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
        override func stopLoading() {}

        override func startLoading() {
            guard let url = request.url, let responder = Self.responder else {
                client?.urlProtocol(self, didFailWithError: URLError(.badURL))
                return
            }
            let host = url.host ?? ""
            Self.hitCounts[host, default: 0] += 1
            let (status, data, err) = responder(url)
            if let err {
                client?.urlProtocol(self, didFailWithError: err)
                return
            }
            let resp = HTTPURLResponse(url: url, statusCode: status,
                                       httpVersion: "HTTP/1.1", headerFields: nil)!
            client?.urlProtocol(self, didReceive: resp, cacheStoragePolicy: .notAllowed)
            client?.urlProtocol(self, didLoad: data)
            client?.urlProtocolDidFinishLoading(self)
        }
    }

    private func withMockSession(_ body: @escaping (URL) -> (Int, Data, Error?),
                                 _ run: () async throws -> Void) async rethrows {
        let cfg = URLSessionConfiguration.ephemeral
        cfg.protocolClasses = [KLineMockProtocol.self]
        HTTPFetch.sessionOverride = URLSession(configuration: cfg)
        KLineMockProtocol.responder = body
        KLineMockProtocol.hitCounts = [:]
        defer {
            HTTPFetch.sessionOverride = nil
            KLineMockProtocol.responder = nil
            KLineMockProtocol.hitCounts = [:]
        }
        try await run()
    }

    func testPeriodKeyCoversYearly() {
        XCTAssertEqual(KLineService.periodKey(.daily), "day")
        XCTAssertEqual(KLineService.periodKey(.weekly), "week")
        XCTAssertEqual(KLineService.periodKey(.monthly), "month")
        XCTAssertEqual(KLineService.periodKey(.yearly), "year")
        XCTAssertNil(KLineService.periodKey(.minute))
        XCTAssertNil(KLineService.periodKey(.m60))
    }

    /// 年K前复权必须走腾讯（`year` + `qfqyear`）——原先只有东财一条路，东财瞬断就整块报错。
    func testYearlyQfqUsesTencentPrimary() async throws {
        try await withMockSession({ url in
            let s = url.absoluteString
            if s.contains("proxy.finance.qq.com"), s.contains("param=sh600276,year,") {
                let body = #"{"data":{"sh600276":{"qfqyear":[["2015-12-31","20.0","22.0","23.0","19.0","1000",{},"1.0","2200.0",""],["2026-12-29","59.86","42.91","65.63","41.89","165239734",{},"258.99","86072947.85","240"]]}}}"#
                return (200, Data(body.utf8), nil)
            }
            return (500, Data("unexpected".utf8), nil)
        }, {
            let r = await KLineService.fetchKLine(fullCode: "sh600276", period: .yearly,
                                                  count: 120, adjust: .qfq)
            let res = try XCTUnwrap(r)
            XCTAssertEqual(res.source, .tencent)
            XCTAssertTrue(res.adjusted)
            XCTAssertEqual(res.items.map(\.date), ["2015-12-31", "2026-12-29"])
            XCTAssertEqual(res.items.last?.close ?? 0, 42.91, accuracy: 1e-6)
            XCTAssertEqual(res.items.last?.amount ?? 0, 86_072_947.85 * 10_000, accuracy: 1)
        })
    }

    /// 指数没有复权：腾讯年K回包键是无前缀的 `year`（而不是 `qfqyear`）。
    func testYearlyIndexParsesUnprefixedYearKey() async throws {
        try await withMockSession({ url in
            if url.absoluteString.contains("proxy.finance.qq.com"),
               url.absoluteString.contains("param=sh000001,year,") {
                let body = #"{"data":{"sh000001":{"year":[["1990-12-31","96.05","127.61","127.61","95.79","1884.00",{},"0.00","93.60","0.00","0.00"]]}}}"#
                return (200, Data(body.utf8), nil)
            }
            return (500, Data("unexpected".utf8), nil)
        }, {
            let r = await KLineService.fetchKLine(fullCode: "sh000001", period: .yearly,
                                                  count: 120, adjust: .qfq)
            let res = try XCTUnwrap(r)
            XCTAssertEqual(res.source, .tencent)
            XCTAssertEqual(res.items.first?.date, "1990-12-31")
            XCTAssertEqual(res.items.first?.close ?? 0, 127.61, accuracy: 1e-6)
        })
    }

    /// 东财连接被掐断（-1005）属于瞬时失败：换新连接重试一次应拿到数据，而不是直接报"年K数据缺失"。
    func testEastmoneyKLineRetriesTransientConnectionLoss() async throws {
        var eastmoneyCalls = 0
        try await withMockSession({ url in
            let s = url.absoluteString
            if s.contains("push2his.eastmoney.com/api/qt/stock/kline/get"), s.contains("klt=103") {
                eastmoneyCalls += 1
                if eastmoneyCalls == 1 {
                    return (0, Data(), URLError(.networkConnectionLost))
                }
                let body = #"{"rc":0,"data":{"code":"600276","klines":["2026-11-28,50.00,52.00,53.00,49.00,1000,52000000.00,2.0","2026-12-29,59.86,42.95,65.63,41.89,165237070,860718071022.00,-27.66"]}}"#
                return (200, Data(body.utf8), nil)
            }
            return (500, Data("unexpected".utf8), nil)
        }, {
            // 月K前复权走东财 kline（年K已改走腾讯，用月K验证东财重试链路）
            let r = await KLineService.fetchKLine(fullCode: "sh600276", period: .monthly,
                                                  count: 120, adjust: .qfq)
            let res = try XCTUnwrap(r)
            XCTAssertEqual(res.source, .eastmoney)
            XCTAssertEqual(res.items.map(\.date), ["2026-11-28", "2026-12-29"])
            XCTAssertEqual(eastmoneyCalls, 2, "首次 -1005 后必须重试一次")
        })
    }

    /// 回包解析失败（HTTP 200 但无有效行）不是瞬断：不应在同一个坏响应上反复重试。
    func testEastmoneyKLineDoesNotRetryOnParseFailure() async throws {
        try await withMockSession({ url in
            if url.absoluteString.contains("push2his.eastmoney.com/api/qt/stock/kline/get") {
                return (200, Data("<html>bad</html>".utf8), nil)
            }
            return (500, Data("unexpected".utf8), nil)
        }, {
            let r = await KLineService.fetchKLine(fullCode: "sh600276", period: .monthly,
                                                  count: 120, adjust: .qfq)
            XCTAssertNil(r)
            XCTAssertEqual(KLineMockProtocol.hitCounts["push2his.eastmoney.com"], 1,
                           "解析失败不重试")
        })
    }
}
