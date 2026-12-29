"""Run a local web app in an isolated browser session."""
from pathlib import Path
import sys

def windows_player():
    import webview

    window = webview.create_window("LonghornSofaOS TV app", Path(sys.argv[2]).as_uri(),
                                   width=1152, height=648, fullscreen="--fullscreen" in sys.argv)

    def bind_back():
        window.run_js("""
            window.close = () => window.pywebview.api.destroy()
            window.addEventListener('keydown', event => {
                if (['Escape', 'BrowserBack', 'Backspace'].includes(event.key)) {
                    event.preventDefault()
                    window.close()
                }
            }, true)
        """)

    window.expose(window.destroy)
    window.events.loaded += bind_back
    webview.start(gui="edgechromium")


def linux_player():
    from PySide6.QtCore import Qt, QUrl
    from PySide6.QtGui import QKeySequence, QShortcut
    from PySide6.QtWebEngineCore import QWebEngineUrlRequestInterceptor, QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWidgets import QApplication

    class ProjectFiles(QWebEngineUrlRequestInterceptor):
        def interceptRequest(self, request):
            url = request.requestUrl()
            if url.isLocalFile():
                request.block(not Path(url.toLocalFile()).resolve().is_relative_to(root))
            elif url.scheme() not in ("https", "data", "blob", "about"):
                request.block(True)

    app = QApplication([])
    root, entry = map(Path, sys.argv[1:3])
    root = root.resolve()
    view = QWebEngineView()
    page = view.page()
    interceptor = ProjectFiles(page)
    page.setUrlRequestInterceptor(interceptor)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
    page.loadFinished.connect(lambda ok: None if ok else app.exit(1))
    page.windowCloseRequested.connect(view.close)
    for key in (Qt.Key.Key_Escape, Qt.Key.Key_Back, Qt.Key.Key_Backspace):
        shortcut = QShortcut(QKeySequence(key), view)
        shortcut.activated.connect(view.close)
    view.setWindowTitle("LonghornSofaOS TV app")
    view.load(QUrl.fromLocalFile(str(entry)))
    if "--fullscreen" in sys.argv:
        view.showFullScreen()
    else:
        view.resize(1152, 648)
        view.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(windows_player() if sys.platform == "win32" else linux_player())
