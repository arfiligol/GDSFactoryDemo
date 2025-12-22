import gdsfactory as gf
from gdsfactory.generic_tech import LAYER

# 1. 定義原子元件 (Sub-component)
# 就像定義一個 Function 或 Class，這是一個可重複使用的模組
pad = gf.Component("pad_atom")
pad << gf.components.rectangle(size=(4, 10), layer=LAYER.M1)

# 2. 定義總成 (Assembly / Top-level Component)
# 這是我們最終要產出的晶片或設計
c = gf.Component("split_system")

# 3. 加入參考 (References)
# 使用 << 運算子將 'pad' 加入到 'c' 中
# 這就像是在資料夾中建立了捷徑 (Shortcut) 或指標
left_ref = c << pad
right_ref = c << pad

# 此時 left_ref 和 right_ref 重疊在 (0,0)

# 4. 移動參考 (Move References)
# 我們可以獨立移動這些捷徑，而不會影響原本的 'pad' 定義
left_ref.xmax = -0.5  # 讓左邊金屬的右緣停在 x=-0.5
right_ref.xmin = 0.5  # 讓右邊金屬的左緣停在 x=+0.5
# 這樣中間就產生了 1.0 的 Gap

# 5. 加入基板 (Wrapper / Bbox)
# 我們希望基板包覆「整個」目前的設計
# bbox 是一個 component，它會根據傳入的 component (這裡是 c) 自動計算邊界
wafer_box = c << gf.components.bbox(
    component=c,  # 目標：我要包住 'c' 裡面所有的東西
    layer=LAYER.WAFER,  # 畫在哪一層
    top=2,
    bottom=2,
    left=2,
    right=2,
)

# 顯示結果
c.show()
