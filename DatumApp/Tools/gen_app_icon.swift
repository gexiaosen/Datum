import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

// App 图标矢量生成器 —— Datum v3「方孔盘 · 双郭」。
//
// ## 几何来源（256 画布，与 docs/brand/assets/svg/datum-tile.svg 同一母版）
//   · 朱砂圆角方：x/y=25，边长 206，圆角 54，色 #B33A2B
//   · 纸白双郭：96 基准画布按 140/96 缩放后居中于 (58,58)，色 #F6F1E7
//     - 圆盘 r43
//     - 外郭沟：r37.2 描边 2
//     - 内郭沟：rect 31.8,31.8,32.4×32.4 rx2.4，描边 2.2
//     - 方孔：rect 37,37,22×22 rx1.6
//   · 投影只属于 App 图标：1024 画布上 0/28/30 rgba(80,22,14,.30)
//     与 0/3/6 rgba(80,22,14,.12) 两层软阴影。
//
// ## 用法
//   swift gen_app_icon.swift <输出.png> [边长，默认 1024]
//   全套尺寸 + 重建 icns：见同目录 gen_app_icon.sh

private let canvas: CGFloat = 256
private let tileInset: CGFloat = 25
private let tileSize: CGFloat = 206
private let tileRadius: CGFloat = 54
private let coinHeight: CGFloat = 140

// 品牌色：朱砂 #B33A2B、纸白 #F6F1E7（只此两色）
private let cinnabar = (r: 0xB3 / 255.0, g: 0x3A / 255.0, b: 0x2B / 255.0)
private let paper = (r: 0xF6 / 255.0, g: 0xF1 / 255.0, b: 0xE7 / 255.0)

// 双郭（96 基准画布）
private let discRadius: CGFloat = 43
private let outerRingRadius: CGFloat = 37.2
private let outerRingWidth: CGFloat = 2
private let innerRingRect = CGRect(x: 31.8, y: 31.8, width: 32.4, height: 32.4)
private let innerRingRadius: CGFloat = 2.4
private let innerRingWidth: CGFloat = 2.2
private let holeRect = CGRect(x: 37, y: 37, width: 22, height: 22)
private let holeRadius: CGFloat = 1.6

private func color(_ c: (r: Double, g: Double, b: Double), _ alpha: Double = 1) -> CGColor {
    CGColor(srgbRed: CGFloat(c.r), green: CGFloat(c.g), blue: CGFloat(c.b), alpha: CGFloat(alpha))
}

private func circlePath(center: CGPoint, radius: CGFloat) -> CGPath {
    CGPath(ellipseIn: CGRect(x: center.x - radius, y: center.y - radius,
                             width: radius * 2, height: radius * 2),
           transform: nil)
}

private func roundedRectPath(_ rect: CGRect, radius: CGFloat) -> CGPath {
    CGPath(roundedRect: rect, cornerWidth: radius, cornerHeight: radius, transform: nil)
}

private func render(size: Int, to path: String) -> Bool {
    let space = CGColorSpace(name: CGColorSpace.sRGB) ?? CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8,
                              bytesPerRow: 0, space: space,
                              bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return false }
    let s = CGFloat(size) / canvas
    let p = CGFloat(size) / 1024   // 投影参数按 1024 画布标注

    // 翻成 y 向下的图像坐标系，让上面那批 SVG 常量能原样用
    ctx.translateBy(x: 0, y: CGFloat(size))
    ctx.scaleBy(x: 1, y: -1)

    // 1) 朱砂圆角方 + 两层软投影
    let tile = CGRect(x: tileInset * s, y: tileInset * s,
                      width: tileSize * s, height: tileSize * s)
    let tilePath = roundedRectPath(tile, radius: tileRadius * s)

    // y 轴已翻转，向下投影在 CG 用户坐标里是负 y
    ctx.saveGState()
    ctx.setShadow(offset: CGSize(width: 0, height: -28 * p),
                  blur: 30 * p, color: color((80 / 255.0, 22 / 255.0, 14 / 255.0), 0.30))
    ctx.addPath(tilePath)
    ctx.setFillColor(color(cinnabar))
    ctx.fillPath()
    ctx.restoreGState()

    ctx.saveGState()
    ctx.setShadow(offset: CGSize(width: 0, height: -3 * p),
                  blur: 6 * p, color: color((80 / 255.0, 22 / 255.0, 14 / 255.0), 0.12))
    ctx.addPath(tilePath)
    ctx.setFillColor(color(cinnabar))
    ctx.fillPath()
    ctx.restoreGState()

    ctx.addPath(tilePath)
    ctx.setFillColor(color(cinnabar))
    ctx.fillPath()

    // 2) 纸白双郭：96 基准画布按 140/96 缩放，居中放在 256 画布
    ctx.saveGState()
    let coinScale = coinHeight / 96
    ctx.translateBy(x: (canvas - coinHeight) / 2 * s, y: (canvas - coinHeight) / 2 * s)
    ctx.scaleBy(x: coinScale * s, y: coinScale * s)

    let center = CGPoint(x: 48, y: 48)
    ctx.addPath(circlePath(center: center, radius: discRadius))
    ctx.setFillColor(color(paper))
    ctx.fillPath()

    ctx.setLineCap(.butt)
    ctx.setLineJoin(.miter)
    ctx.addPath(circlePath(center: center, radius: outerRingRadius))
    ctx.setLineWidth(outerRingWidth)
    ctx.setStrokeColor(color(cinnabar))
    ctx.strokePath()

    ctx.addPath(roundedRectPath(innerRingRect, radius: innerRingRadius))
    ctx.setLineWidth(innerRingWidth)
    ctx.setStrokeColor(color(cinnabar))
    ctx.strokePath()

    ctx.addPath(roundedRectPath(holeRect, radius: holeRadius))
    ctx.setFillColor(color(cinnabar))
    ctx.fillPath()

    ctx.restoreGState()

    guard let image = ctx.makeImage(),
          let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL,
                                                    UTType.png.identifier as CFString, 1, nil) else { return false }
    CGImageDestinationAddImage(dest, image, nil)
    return CGImageDestinationFinalize(dest)
}

let args = CommandLine.arguments
guard args.count >= 2 else {
    FileHandle.standardError.write("用法: gen_app_icon.swift <输出.png> [边长]\n".data(using: .utf8)!)
    exit(2)
}
let size = args.count >= 3 ? (Int(args[2]) ?? 1024) : 1024
guard render(size: size, to: args[1]) else {
    FileHandle.standardError.write("渲染失败\n".data(using: .utf8)!)
    exit(1)
}
print("已生成 \(size)×\(size) → \(args[1])")