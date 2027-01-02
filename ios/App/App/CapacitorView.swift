import SwiftUI
import Capacitor
import WebKit

public struct CapacitorView: UIViewControllerRepresentable {
    public func makeUIViewController(context: Context) -> CAPBridgeViewController {
        GameViewController()
    }

    public func updateUIViewController(_ vc: CAPBridgeViewController, context: Context) {}
}

/// The game's page. Keeps a copy of the player's progress in a file, because iOS can clear a web page's storage when
/// the device is short of space. Also tells the page how far down the iPad's window buttons reach, which the safe area
/// leaves out.
private final class GameViewController: CAPBridgeViewController, WKScriptMessageHandler {
    private var corner: CGFloat = 0

    override func webViewConfiguration(for instanceConfiguration: InstanceConfiguration) -> WKWebViewConfiguration {
        let configuration = super.webViewConfiguration(for: instanceConfiguration)
        // A long press shouldn't select the words on the page.
        configuration.preferences.isTextInteractionEnabled = false
        return configuration
    }

    // Scripts are added here, not in webViewConfiguration(for:), because Capacitor swaps in its own content controller
    // after that. The page loads after this.
    override func capacitorDidLoad() {
        let content = webView?.configuration.userContentController
        content?.add(self, name: "ready")
        content?.addUserScript(WKUserScript(
            source: "webkit.messageHandlers.ready.postMessage(0)", injectionTime: .atDocumentEnd, forMainFrameOnly: true))
        if let saves = Saves.read() {
            // Runs before the game does, and only fills storage that came back empty.
            let source = """
            try {
              if (!localStorage.length) for (const [k, v] of Object.entries(\(saves))) localStorage.setItem(k, v);
            } catch (e) {}
            """
            content?.addUserScript(
                WKUserScript(source: source, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }
        NotificationCenter.default.addObserver(
            self, selector: #selector(backUp), name: UIApplication.willResignActiveNotification, object: nil)
    }

    @objc private func backUp() {
        webView?.evaluateJavaScript("localStorage.length ? JSON.stringify(localStorage) : null") { result, _ in
            if let json = result as? String { Saves.write(json) }
        }
    }

    /// The page has loaded: whatever it was told before then is lost.
    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        tellCorner()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        guard #available(iOS 26.0, *) else { return }
        let now = max(0, view.edgeInsets(for: .safeArea(cornerAdaptation: .vertical)).top - view.safeAreaInsets.top)
        guard now != corner else { return }
        corner = now
        tellCorner()
    }

    private func tellCorner() {
        webView?.evaluateJavaScript("document.documentElement.style.setProperty('--corner', '\(corner)px')")
    }
}

/// The copy of the game's web storage, as JSON, in Application Support. Device backups include it.
private enum Saves {
    static let file = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("saves.json")

    static func write(_ json: String) {
        try? FileManager.default.createDirectory(at: file.deletingLastPathComponent(), withIntermediateDirectories: true)
        try? json.write(to: file, atomically: true, encoding: .utf8)
    }

    static func read() -> String? {
        guard let data = try? Data(contentsOf: file),
              (try? JSONSerialization.jsonObject(with: data)) is [String: String] else { return nil }
        return String(data: data, encoding: .utf8)
    }
}
