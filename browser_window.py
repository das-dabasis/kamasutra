from pathlib import Path
import sys


def main():
    nandi = Path(__file__).resolve().parent.parent / "Nandi"
    sys.path.insert(0, str(nandi))
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtQuickControls2 import QQuickStyle
    from run_app import load_local_environment
    from genie_assistant.qt.browser_bridge import BrowserBridge

    load_local_environment(nandi / ".env")
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    bridge = BrowserBridge()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.load(QUrl.fromLocalFile(str(nandi / "qt/qml/KamaSutraBrowser.qml")))
    if not engine.rootObjects():
        raise SystemExit("Could not open the KamaSutra browser interface.")
    engine.rootObjects()[0].show()
    app.aboutToQuit.connect(bridge._browser_workspace.close)
    if "--smoke-test" in sys.argv:
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
