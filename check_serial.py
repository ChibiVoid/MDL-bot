import serial.tools.list_ports

def list_ports():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("シリアルポートが見つかりません。micro:bitが接続されているか確認してください。")
        return

    print("=== 接続されているシリアルポート一覧 ===")
    for port, desc, hwid in sorted(ports):
        print(f"ポート: {port}\n  説明: {desc}\n  ハードウェアID: {hwid}\n")
        if "usbmodem" in port.lower() or "microbit" in desc.lower():
            print(f"🌟 おそらくこれがmicro:bitです: {port}\n")

if __name__ == '__main__':
    list_ports()
