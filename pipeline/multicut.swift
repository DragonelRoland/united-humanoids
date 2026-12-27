// Cuts a subject out of one image in several boxes and joins the pieces in place.
// For a robot whose dark base the subject lifting misses when it sees the whole body.
//   multicut <in> <out.png> <height_px> <x0,y0,x1,y1> [<x0,y0,x1,y1> ...]   (fractions, origin top left)
//   rect:x0,y0,x1,y1 (pixels, origin top left) keeps that part of the image as it is, where the lifting leaves a hole
import Foundation
import Vision
import CoreImage
import ImageIO

let a = CommandLine.arguments
guard a.count >= 5 else { print("usage: multicut <in> <out.png> <height> <box> [<box> ...]"); exit(2) }
let outH = CGFloat(Double(a[3]) ?? 720)
guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, nil),
      let full = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("cannot read \(a[1])"); exit(1) }
let W = CGFloat(full.width), H = CGFloat(full.height)
var canvas = CIImage(color: .clear).cropped(to: CGRect(x: 0, y: 0, width: W, height: H))
for arg in a[4...] {
    if arg.hasPrefix("rect:") {   // rect:x0,y0,x1,y1 in pixels: this part of the image is kept as it is
        let p = arg.dropFirst(5).split(separator: ",").compactMap { Double($0) }
        guard p.count == 4 else { print("bad rect \(arg)"); exit(2) }
        let r = CGRect(x: p[0], y: Double(H) - p[3], width: p[2] - p[0], height: p[3] - p[1])
        canvas = CIImage(cgImage: full).cropped(to: r).composited(over: canvas)
        continue
    }
    let f = arg.split(separator: ",").compactMap { Double($0) }
    guard f.count == 4 else { print("bad box \(arg)"); exit(2) }
    let r = CGRect(x: (CGFloat(f[0]) * W).rounded(), y: (CGFloat(f[1]) * H).rounded(),
                   width: (CGFloat(f[2] - f[0]) * W).rounded(), height: (CGFloat(f[3] - f[1]) * H).rounded())
    guard let cg = full.cropping(to: r) else { print("bad crop \(arg)"); exit(1) }
    let handler = VNImageRequestHandler(cgImage: cg)
    let req = VNGenerateForegroundInstanceMaskRequest()
    try handler.perform([req])
    guard let res = req.results?.first else { print("no subject in \(arg)"); continue }
    let buf = try res.generateMaskedImage(ofInstances: res.allInstances, from: handler, croppedToInstancesExtent: false)
    let piece = CIImage(cvPixelBuffer: buf).transformed(by: CGAffineTransform(translationX: r.minX, y: H - r.minY - r.height))
    canvas = piece.composited(over: canvas)
}
let ctx = CIContext()
let cs = CGColorSpace(name: CGColorSpace.sRGB)!
var px = [UInt8](repeating: 0, count: Int(W * H) * 4)
ctx.render(canvas, toBitmap: &px, rowBytes: Int(W) * 4, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .RGBA8, colorSpace: cs)
var x0 = Int(W), y0 = Int(H), x1 = -1, y1 = -1
for y in 0..<Int(H) { for x in 0..<Int(W) where px[(y * Int(W) + x) * 4 + 3] > 24 {
    if x < x0 { x0 = x }; if x > x1 { x1 = x }; if y < y0 { y0 = y }; if y > y1 { y1 = y } } }
guard x1 >= 0 else { print("nothing cut out"); exit(1) }
// the bitmap's rows run top to bottom, Core Image's y runs bottom to top
var ci = canvas.cropped(to: CGRect(x: CGFloat(x0), y: H - CGFloat(y1) - 1, width: CGFloat(x1 - x0 + 1), height: CGFloat(y1 - y0 + 1)))
ci = ci.transformed(by: CGAffineTransform(translationX: -ci.extent.minX, y: -ci.extent.minY))
let s = outH / ci.extent.height
if s < 1 { ci = ci.transformed(by: CGAffineTransform(scaleX: s, y: s)) }
try ctx.writePNGRepresentation(of: ci, to: URL(fileURLWithPath: a[2]), format: .RGBA8, colorSpace: cs)
print("\(a[2]) \(Int(ci.extent.width))x\(Int(ci.extent.height)) from x \(x0)-\(x1) y \(y0)-\(y1)")
