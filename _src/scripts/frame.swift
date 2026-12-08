import AVFoundation
import AppKit
let a = CommandLine.arguments  // frame <video> <segundos> <salida.png> [ancho]
let gen = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: a[1])))
gen.requestedTimeToleranceBefore = .zero; gen.requestedTimeToleranceAfter = .zero
if a.count > 4, let w = Double(a[4]) { gen.maximumSize = CGSize(width: w, height: w) }
let img = try! gen.copyCGImage(at: CMTime(seconds: Double(a[2])!, preferredTimescale: 600), actualTime: nil)
let rep = NSBitmapImageRep(cgImage: img)
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
