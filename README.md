# enc-dec

这是一个练习 Python 字符串处理的可逆文本转换库。它不提供可靠的保密性或完整性保护，请勿用于密码、个人隐私或其他敏感数据。

## 使用

只依赖 Python 3.6 及以上版本的标准库。在 `enc_dec.py` 所在目录运行以下示例。

```python
from enc_dec import enc_dec

sender = enc_dec()
encoded = sender.mainc("1", "Hello world!", -123)
assert enc_dec().mainc("2", encoded, -123) == "Hello world!"

encoded = sender.mainc("1", "你好，世界！")
saved_seed = sender.seed
assert enc_dec().mainc("2", encoded, saved_seed) == "你好，世界！"
```

- `"1"` 转换文本，`"2"` 恢复文本。恢复时必须传入与转换时相同的整数或十进制整数字符串，包括正负号。
- 自动生成时，在下一次调用前保存 `sender.seed`。转换结果可能含控制字符，写入文件时应避免自动转换换行符。
- 非字符串文本、缺少恢复参数或不支持的参数类型会触发 `TypeError`。非法模式、无效整数格式和孤立代理码位会触发 `ValueError`。请处理异常，不要用字符串 `"error"` 判断是否失败。
- 恢复 1.0.0 版生成的结果时，使用原发送实例实际记录的 `seed`。旧版本在处理某些含空格或标点的输入时可能更改其符号。

## 回归测试

```sh
python3 -m unittest -v
```

测试覆盖独立实例往返、整分钟自动生成、旧版样例、Unicode 边界、重复解码及非法输入。
