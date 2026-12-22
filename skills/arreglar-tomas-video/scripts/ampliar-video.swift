// Amplía un video chico con el escalador de Apple (VideoToolbox, macOS 26). Corre en la Mac: no cuesta créditos ni sale nada a internet.
// Lee cuadros nv12 crudos por la entrada y los escribe ampliados por la salida.
//   ffmpeg -i chico.mp4 -pix_fmt nv12 -f rawvideo - | ./ampliar-video ANCHO ALTO [ESCALA] | ffmpeg -f rawvideo -pix_fmt nv12 -s AxB -r FPS -i - grande.mp4
import Foundation
import VideoToolbox
import CoreMedia
func di(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
let A = CommandLine.arguments, W = Int(A[1])!, H = Int(A[2])!, K = A.count > 3 ? Int(A[3])! : 2
// El escalador «grande» pide bajar un modelo de Apple; este (el de videollamadas) ya viene en el sistema y trabaja al doble.
guard VTLowLatencySuperResolutionScalerConfiguration.isSupported else { di("Esta Mac no trae el escalador"); exit(2) }
di("escalas para \(W)x\(H): \(VTLowLatencySuperResolutionScalerConfiguration.supportedScaleFactors(frameWidth: W, frameHeight: H))")
let cfg = VTLowLatencySuperResolutionScalerConfiguration(frameWidth: W, frameHeight: H, scaleFactor: Float(K))
func bolsa(_ d: [String: Any]) -> CVPixelBufferPool { var p: CVPixelBufferPool?; CVPixelBufferPoolCreate(nil, nil, d as CFDictionary, &p); return p! }
let pe = bolsa(cfg.sourcePixelBufferAttributes), ps = bolsa(cfg.destinationPixelBufferAttributes); di("entrada \(cfg.sourcePixelBufferAttributes)\nsalida \(cfg.destinationPixelBufferAttributes)")
func nuevo(_ p: CVPixelBufferPool) -> CVPixelBuffer { var b: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, p, &b); return b! }
let color: [CFString: CFString] = [kCVImageBufferColorPrimariesKey: kCVImageBufferColorPrimaries_ITU_R_709_2, kCVImageBufferTransferFunctionKey: kCVImageBufferTransferFunction_ITU_R_709_2, kCVImageBufferYCbCrMatrixKey: kCVImageBufferYCbCrMatrix_ITU_R_709_2]
var ses: VTPixelTransferSession?; VTPixelTransferSessionCreate(allocator: nil, pixelTransferSessionOut: &ses)
func crudo(_ w: Int, _ h: Int) -> CVPixelBuffer { var b: CVPixelBuffer?; CVPixelBufferCreate(nil, w, h, kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange, [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &b); for (k, v) in color { CVBufferSetAttachment(b!, k, v, .shouldPropagate) }; return b! }
let ent = FileHandle.standardInput, sal = FileHandle.standardOutput, n = W * H * 3 / 2, W2 = W * K, H2 = H * K
func lee() -> Data? { var d = Data(); while d.count < n { let x = ent.readData(ofLength: n - d.count); if x.isEmpty { return nil }; d.append(x) }; return d }
func mete(_ d: Data) -> CVPixelBuffer { let b = crudo(W, H); CVPixelBufferLockBaseAddress(b, []); d.withUnsafeBytes { p in var o = 0; for pl in 0..<2 { let q = CVPixelBufferGetBaseAddressOfPlane(b, pl)!, s = CVPixelBufferGetBytesPerRowOfPlane(b, pl); for y in 0..<(pl == 0 ? H : H / 2) { memcpy(q + y * s, p.baseAddress! + o, W); o += W } } }; CVPixelBufferUnlockBaseAddress(b, []); let c = nuevo(pe); VTPixelTransferSessionTransferImage(ses!, from: b, to: c); for (k, v) in color { CVBufferSetAttachment(c, k, v, .shouldPropagate) }; return c }
func saca(_ c: CVPixelBuffer) { let b = crudo(W2, H2); VTPixelTransferSessionTransferImage(ses!, from: c, to: b); CVPixelBufferLockBaseAddress(b, .readOnly); var d = Data(capacity: W2 * H2 * 3 / 2); for pl in 0..<2 { let q = CVPixelBufferGetBaseAddressOfPlane(b, pl)!, s = CVPixelBufferGetBytesPerRowOfPlane(b, pl); for y in 0..<(pl == 0 ? H2 : H2 / 2) { d.append(Data(bytes: q + y * s, count: W2)) } }; CVPixelBufferUnlockBaseAddress(b, .readOnly); sal.write(d) }
let proc = VTFrameProcessor(); try proc.startSession(configuration: cfg)
var i = 0; let t0 = Date()
while let d = lee() { try autoreleasepool { let t = CMTime(value: CMTimeValue(i), timescale: 30), f = VTFrameProcessorFrame(buffer: mete(d), presentationTimeStamp: t)!, o = VTFrameProcessorFrame(buffer: nuevo(ps), presentationTimeStamp: t)!
  let p = VTLowLatencySuperResolutionScalerParameters(sourceFrame: f, destinationFrame: o)
  let g = DispatchSemaphore(value: 0); var err: Error?; proc.process(parameters: p) { _, e in err = e; g.signal() }; g.wait(); if let err { throw err }
  saca(o.buffer); i += 1 } }
proc.endSession(); di("LISTO \(i) cuadros en \(String(format: "%.1f", Date().timeIntervalSince(t0))) s")
