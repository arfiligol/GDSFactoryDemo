# Palace 模擬學習文檔

本目錄包含 Palace 電磁模擬在 GDSFactory+ 中的完整學習資源。

## 📚 文檔列表

### 1. [Palace Tutorial](./palace_tutorial.md) ⭐
完整的 Palace 模擬教學文檔，涵蓋：
- Palace 簡介和安裝
- **gplugins 2.0.0+ 新 API** 說明
- 靜電模擬完整教學
- 散射參數模擬教學
- 實際範例
- 最佳實踐和故障排除

**適合**: 所有使用者，從入門到進階

### 2. [API 遷移指南](./palace_api_migration.md)
從 gplugins 1.4.2 升級到 2.0.0 的遷移指南：
- API 變更對照表
- 快速遷移範例
- 遷移檢查清單

**適合**: 需要升級現有程式碼的使用者

### 3. [範例程式碼](./palace_examples.py)
可執行的 Python 範例程式：
- 基本靜電模擬
- 使用新 API (`solver_config`)

**適合**: 想要快速上手的使用者

## 🚀 快速開始

1. **確認環境**:
   ```bash
   # 檢查 gplugins 版本
   python -c "import gplugins; print(gplugins.__version__)"
   # 應該顯示 2.0.0 或更高
   
   # 檢查 Palace
   palace --version
   ```

2閱讀 [Palace Tutorial](./palace_tutorial.md)

3. **執行範例**:
   ```bash
   python palace_examples.py
   ```

## ⚠️ 重要提醒

### gplugins 2.0.0 API 變更

靜電模擬的 API 已改變：

```python
# ❌ 舊 API (v1.4.2)
run_capacitive_simulation_palace(component, element_order=1)

# ✅ 新 API (v2.0.0+)
run_capacitive_simulation_palace(component, solver_config={"Order": 1})
```

詳見 [API 遷移指南](./palace_api_migration.md)

## 📖 學習路徑

### 初學者
1. 閱讀 [Palace Tutorial](./palace_tutorial.md) 的「Palace 簡介」和「安裝需求」
2. 執行 [palace_examples.py](./palace_examples.py)
3. 逐步理解教學中的「靜電模擬」章節

### 進階使用者
1. 詳讀 [Palace Tutorial](./palace_tutorial.md) 的「solver_config 配置」
2. 參考「最佳實踐」優化你的模擬
3. 探索「散射參數模擬」

### 遷移使用者
1. 閱讀 [API 遷移指南](./palace_api_migration.md)
2. 使用遷移檢查清單更新程式碼
3. 測試更新後的程式碼

## 🔗 相關資源

- [Palace 官方文檔](https://awslabs.github.io/palace/)
- [GDSFactory 文檔](https://gdsfactory.github.io/gdsfactory/)
- [gplugins GitHub](https://github.com/gdsfactory/gplugins)

## 📝 版本資訊

- **建立日期**: 2025-12-18
- **適用版本**: gplugins 2.0.0+
- **最後更新**: 2025-12-18

## 💡 獲取幫助

如有問題：
1. 查看 [Palace Tutorial](./palace_tutorial.md) 的「故障排除」章節
2. 訪問 [gplugins GitHub Issues](https://github.com/gdsfactory/gplugins/issues)
3. 參考 [Palace 官方文檔](https://awslabs.github.io/palace/)
