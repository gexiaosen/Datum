import XCTest
@testable import Datum
@testable import DatumCore

final class IndicatorDisplayTests: XCTestCase {

    @MainActor
    func testIndicatorScreenerFormattedValueMatchesWanAndYiUnits() {
        XCTAssertEqual(IndicatorScreenerView.formattedValue(5_000_000), "500.00万")
        XCTAssertEqual(IndicatorScreenerView.formattedValue(50_000), "5.00万")
        XCTAssertEqual(IndicatorScreenerView.formattedValue(500_000_000), "5.00亿")
        XCTAssertEqual(IndicatorScreenerView.formattedValue(nil), "—")
    }
}
