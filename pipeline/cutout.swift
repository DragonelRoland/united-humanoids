// Cuts the main subject out of a maker image and writes a transparent PNG.
// macOS 14 or later only (Vision subject lifting). Not part of the daily fetch.
//
//   swift pipeline/cutout.swift <in> <out.png> [height_px] [x0,y0,x1,y1 as fractions]
//
// The optional box crops the input first (fractions of width and height, origin top left).
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let a = CommandLine.arguments
guard a.count >= 3 else { print("usage: cutout.swift <in> <out.png> [height] [x0,y0,x1,y1]"); exit(2) }
let outH = a.count > 3 ? CGFloat(Double(a[3]) ?? 720) : 720
guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, nil),
      var cg = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("cannot read \(a[1])"); exit(1) }
if a.count > 4 {
    let f = a[4].split(separator: ",").compactMap { Double($0) }
    if f.count == 4 {
        let w = Double(cg.width), h = Double(cg.height)
        let r = CGRect(x: f[0] * w, y: f[1] * h, width: (f[2] - f[0]) * w, height: (f[3] - f[1]) * h)
        if let c = cg.cropping(to: r) { cg = c }
    }
}
let handler = VNImageRequestHandler(cgImage: cg)
let req = VNGenerateForegroundInstanceMaskRequest()
try handler.perform([req])
guard let res = req.results?.first else { print("no subject found"); exit(1) }
let buf = try res.generateMaskedImage(ofInstances: res.allInstances, from: handler, croppedToInstancesExtent: true)
var ci = CIImage(cvPixelBuffer: buf)
let s = outH / ci.extent.height
if s < 1 { ci = ci.transformed(by: CGAffineTransform(scaleX: s, y: s)) }
let ctx = CIContext()
try ctx.writePNGRepresentation(of: ci, to: URL(fileURLWithPath: a[2]), format: .RGBA8,
                               colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("\(a[2]) \(Int(ci.extent.width))x\(Int(ci.extent.height))")
