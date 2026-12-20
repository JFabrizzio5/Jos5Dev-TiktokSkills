// Máscara del sujeto en primer plano (persona, laptop…) con Vision, para poner texto detrás.
// Uso: swift mascara.swift <entrada.jpg> <salida.png>   (la entrada ya debe venir enderezada)
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
let img = CIImage(contentsOf: URL(fileURLWithPath: args[1]))!
let ctx = CIContext()
let handler = VNImageRequestHandler(ciImage: img)
let req = VNGenerateForegroundInstanceMaskRequest()
try handler.perform([req])
guard let obs = req.results?.first else {
    print("sin sujeto"); exit(2)
}
let buf = try obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler)
let mask = CIImage(cvPixelBuffer: buf)
let cg = ctx.createCGImage(mask, from: mask.extent)!
let rep = NSBitmapImageRep(cgImage: cg)
try rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
print("ok")
