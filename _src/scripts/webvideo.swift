// Recodifica un vídeo para la web: H.264 a la anchura pedida y con un bitrate medio fijo,
// audio AAC. Uso: webvideo <entrada> <salida.mp4> <ancho> <bitrate_bps>
import AVFoundation
import Foundation

let args = CommandLine.arguments
guard args.count == 5, let width = Int(args[3]), let bitrate = Int(args[4]) else {
    print("uso: webvideo entrada salida ancho bitrate"); exit(1)
}
let input = URL(fileURLWithPath: args[1]), output = URL(fileURLWithPath: args[2])
try? FileManager.default.removeItem(at: output)

let asset = AVURLAsset(url: input)
let sema = DispatchSemaphore(value: 0)
var videoTrack: AVAssetTrack!, audioTrack: AVAssetTrack?
var natural = CGSize.zero
Task {
    videoTrack = try! await asset.loadTracks(withMediaType: .video).first!
    audioTrack = try! await asset.loadTracks(withMediaType: .audio).first
    natural = try! await videoTrack.load(.naturalSize)
    sema.signal()
}
sema.wait()

let height = Int((Double(width) * Double(natural.height) / Double(natural.width) / 2).rounded()) * 2
let reader = try! AVAssetReader(asset: asset)
let writer = try! AVAssetWriter(outputURL: output, fileType: .mp4)
writer.shouldOptimizeForNetworkUse = true   // moov al principio: empieza a verse antes de bajar entero

let vOut = AVAssetReaderTrackOutput(track: videoTrack, outputSettings: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange,
    kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height,
])
reader.add(vOut)
let vIn = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [
        AVVideoAverageBitRateKey: bitrate,
        AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
        AVVideoMaxKeyFrameIntervalKey: 60,
    ],
])
vIn.expectsMediaDataInRealTime = false
writer.add(vIn)

var aOut: AVAssetReaderTrackOutput?, aIn: AVAssetWriterInput?
if let audioTrack {
    let o = AVAssetReaderTrackOutput(track: audioTrack, outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM])
    reader.add(o); aOut = o
    let i = AVAssetWriterInput(mediaType: .audio, outputSettings: [
        AVFormatIDKey: kAudioFormatMPEG4AAC, AVNumberOfChannelsKey: 2, AVSampleRateKey: 44100, AVEncoderBitRateKey: 128_000,
    ])
    writer.add(i); aIn = i
}

reader.startReading()
writer.startWriting()
writer.startSession(atSourceTime: .zero)
let group = DispatchGroup()
func pump(_ out: AVAssetReaderTrackOutput, _ inp: AVAssetWriterInput, _ label: String) {
    group.enter()
    inp.requestMediaDataWhenReady(on: DispatchQueue(label: label)) {
        while inp.isReadyForMoreMediaData {
            if let s = out.copyNextSampleBuffer() { inp.append(s) } else { inp.markAsFinished(); group.leave(); return }
        }
    }
}
pump(vOut, vIn, "v")
if let aOut, let aIn { pump(aOut, aIn, "a") }
group.wait()
writer.finishWriting { sema.signal() }
sema.wait()
if writer.status != .completed { print("error:", writer.error as Any); exit(1) }
let size = (try? FileManager.default.attributesOfItem(atPath: output.path)[.size] as? Int) ?? 0
print("\(output.lastPathComponent): \(width)x\(height), \(size / 1024) KB")
