// OCR با Apple Vision (عربی+انگلیسی). اجرا: ./ocr img1.png img2.png … → برای هر تصویر «=== مسیر» و سطرهای متن
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    print("=== \(path)")
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["ar-SA", "en-US"]
    req.usesLanguageCorrection = true
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    for o in req.results ?? [] { if let t = o.topCandidates(1).first { print(t.string) } }
}
