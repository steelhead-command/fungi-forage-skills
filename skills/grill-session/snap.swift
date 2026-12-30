import AppKit
import WebKit
let path = CommandLine.arguments[1], out = CommandLine.arguments[2], dark = CommandLine.arguments[3] == "dark"
let app = NSApplication.shared
class D: NSObject, WKNavigationDelegate {
  func webView(_ w: WKWebView, didFinish n: WKNavigation!) {
    DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
      let js = "(function(){var errs=window.__errs||[];document.querySelector('.ans button').click();var c1=document.getElementById('count').textContent;document.getElementById('copy').click();return JSON.stringify({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,h:document.documentElement.scrollHeight,count:c1,box:document.getElementById('outbox').value.slice(0,60),errs:errs,imgs:[].slice.call(document.images).filter(function(i){return !i.complete||i.naturalWidth==0}).length})})()"
      w.evaluateJavaScript(js) { r, e in
        print(r ?? "nil", e ?? "")
        w.evaluateJavaScript("localStorage.clear();window.scrollTo(0,0)") { _,_ in
        let cfg = WKSnapshotConfiguration()
        w.takeSnapshot(with: cfg) { img, _ in
          if let img = img, let t = img.tiffRepresentation, let b = NSBitmapImageRep(data: t), let p = b.representation(using: .png, properties: [:]) { try? p.write(to: URL(fileURLWithPath: out)) }
          exit(0)
        }}
      }
    }
  }
}
let d = D()
let conf = WKWebViewConfiguration()
conf.userContentController.addUserScript(WKUserScript(source: "window.__errs=[];window.addEventListener('error',function(e){window.__errs.push(String(e.message))});", injectionTime: .atDocumentStart, forMainFrameOnly: true))
let w = WKWebView(frame: NSRect(x: 0, y: 0, width: 390, height: 2400), configuration: conf)
w.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
w.navigationDelegate = d
let u = URL(fileURLWithPath: path)
w.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent())
DispatchQueue.main.asyncAfter(deadline: .now() + 30) { print("timeout"); exit(1) }
app.run()
