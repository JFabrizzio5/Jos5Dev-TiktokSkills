// Máscara de la persona, cuadro por cuadro, con Vision de Apple (corre en la Mac, sin créditos). Guarda memoria entre cuadros para que no tiemble.
//   ffmpeg -i toma.mp4 -pix_fmt bgra -f rawvideo - | ./mascara-persona ANCHO ALTO > mascara.gray      (sale un byte por pixel, mismo tamaño)
import Foundation
import Vision
import CoreImage
let W = Int(CommandLine.arguments[1])!, H = Int(CommandLine.arguments[2])!, n = W * H * 4
let ent = FileHandle.standardInput, sal = FileHandle.standardOutput, ctx = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull()])
let r = VNGeneratePersonSegmentationRequest(); r.qualityLevel = .accurate; r.outputPixelFormat = kCVPixelFormatType_OneComponent8
let sec = VNSequenceRequestHandler(); var i = 0; let t0 = Date()
// un solo búfer que se reusa: con readData cada cuadro (8 MB) se quedaba en memoria hasta el final y llenó el disco de intercambio (26-dic)
let buf = UnsafeMutableRawPointer.allocate(byteCount: n, alignment: 64)
func lee() -> Bool { var k = 0; while k < n { let x = read(0, buf + k, n - k); if x <= 0 { return false }; k += x }; return true }
while lee() { try autoreleasepool {
  var b: CVPixelBuffer?; CVPixelBufferCreate(nil, W, H, kCVPixelFormatType_32BGRA, [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &b)
  CVPixelBufferLockBaseAddress(b!, []); let q = CVPixelBufferGetBaseAddress(b!)!, s = CVPixelBufferGetBytesPerRow(b!); for y in 0..<H { memcpy(q + y * s, buf + y * W * 4, W * 4) }; CVPixelBufferUnlockBaseAddress(b!, [])
  try sec.perform([r], on: b!); let m0 = CIImage(cvPixelBuffer: r.results!.first!.pixelBuffer)
  let m = m0.samplingLinear().transformed(by: CGAffineTransform(scaleX: CGFloat(W) / m0.extent.width, y: CGFloat(H) / m0.extent.height)); var o = Data(count: W * H)
  o.withUnsafeMutableBytes { ctx.render(m, toBitmap: $0.baseAddress!, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .L8, colorSpace: nil) }
  sal.write(o); if i == 0 { FileHandle.standardError.write("mascara de Vision \(Int(m0.extent.width))x\(Int(m0.extent.height))\n".data(using: .utf8)!) }; i += 1 } }
FileHandle.standardError.write("LISTO \(i) cuadros en \(String(format: "%.1f", Date().timeIntervalSince(t0))) s\n".data(using: .utf8)!)
