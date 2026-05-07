from microbit import *

# 明るさセンサーの値を定期的にシリアル(USB)へ送信する
while True:
    # 0 (暗い) 〜 255 (明るい) の値を取得
    light_level = display.read_light_level()
    
    # シリアル通信でPCへ送信
    print(light_level)
    
    # LEDマトリクスにも大まかな明るさを表示（デバッグ用）
    if light_level < 50:
        display.show(Image.ASLEEP)
    else:
        display.show(Image.HAPPY)
        
    # 0.5秒ごとに送信 (更新頻度を高くする)
    sleep(500)
