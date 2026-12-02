import AppKit

// Reproducible, schematic sharing image. Run: swift scripts/social-card.swift
let width = 1200, height = 630
let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height,
                             bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                             isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
let ink = NSColor(red: 0.09, green: 0.17, blue: 0.23, alpha: 1)
let blue = NSColor(red: 0.69, green: 0.81, blue: 0.87, alpha: 1)
let copper = NSColor(red: 0.90, green: 0.63, blue: 0.47, alpha: 1)
ink.setFill()
NSBezierPath(rect: NSRect(x: 0, y: 0, width: width, height: height)).fill()
blue.setStroke()
for (rx, ry) in [(180.0,130.0),(130.0,85.0),(55.0,35.0)] {
    let path = NSBezierPath(ovalIn: NSRect(x: 960-rx, y: 315-ry, width: rx*2, height: ry*2))
    path.lineWidth = 1.5
    path.stroke()
}
for (x,y,r) in [(920.0,335.0,18.0),(1000.0,295.0,12.0)] {
    copper.setFill()
    NSBezierPath(ovalIn: NSRect(x:x-r,y:y-r,width:r*2,height:r*2)).fill()
}
blue.setFill()
NSBezierPath(ovalIn: NSRect(x:1071,y:401,width:18,height:18)).fill()
func text(_ value: String, _ x: CGFloat, _ y: CGFloat, _ size: CGFloat, _ color: NSColor, serif: Bool = false) {
    let font = serif ? (NSFont(name:"Georgia",size:size) ?? NSFont.systemFont(ofSize:size)) : NSFont.systemFont(ofSize:size)
    (value as NSString).draw(at: NSPoint(x:x,y:y),withAttributes:[.font:font,.foregroundColor:color])
}
text("ASTROPHYSICS / PLANETARY DYNAMICS",80,430,23,blue)
text("Mario Sucerquia",80,315,72,.white,serif:true)
text("Small worlds. Complex orbits.",80,230,34,blue,serif:true)
text("IPAG · Université Grenoble Alpes · Stellar-MADE",80,90,22,blue)
NSGraphicsContext.restoreGraphicsState()
try bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"public/assets/social.png"))
print("Wrote public/assets/social.png (1200 × 630)")
