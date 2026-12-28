# ae_crypto

> Target: `windows-x86_64-gnu`

`ae/crypto` 是 aelang 官方纯算法密码学、哈希、校验和、伪随机数与概率分布采样库，零操作系统依赖（仅概率分布依赖纯算法 `ae/math`），所有公开类型与函数扁平导出在根命名空间下。

- **零隐式堆分配**：除内存困难口令派生（`Scrypt`、`Argon2` / `Argon2id`）与 `O(1)` 别名采样表（`WeightedAliasTable`）显式接收 `core::Allocator`（敏感工作区在释放前以 `volatile` 方式清零）外，其余所有算法（含 P-256/P-384/secp256k1、ML-KEM 与最高 4096 位 RSA）均为栈上值类型。
- **常量时间与侧信道防护**：提供基于 `volatile` 屏障的常量时间原语（`ct_*`）与安全擦除（`secure_zero_bytes` / `secure_zero$[T]`）；AES 采用纯代数位切片实现（零 S-box 查表）；椭圆曲线与 RSA 均采用常量时间 Montgomery 算术与固定窗口查表；ML-KEM 解封装实现恒定时间隐式拒绝；AEAD 验证失败时清零明文缓冲区。
- **与 `core` 契约无缝集成**：流式哈希、校验和与 MAC 均提供 `write`（对接 `core::Writer`）；随机数生成器均提供 `fill` 与 `as_random`（对接 `core::Random`）；错误统一归属 `ERROR_DOMAIN`。
- **安全提示**：`Md5`、`Sha1`、`HmacSha1`、`Pbkdf2Sha1`、裸 CBC 模式（`Aes128Cbc` / `Aes256Cbc`）与 `Rsa::encrypt_pkcs1v15` / `decrypt_pkcs1v15` 仅保留用于历史协议与格式兼容；新设计请优先选用 `Sha256` / `Blake3`、`ChaCha20Poly1305` / `XChaCha20Poly1305` / `Aes256Gcm` / `Aes256GcmSiv`、`Argon2id`、`X25519` / `Ed25519` / `P256` / `P384`、`MlKem768` 与 `Rsa::sign_pss` / `encrypt_oaep`。

## 模块总览

| 分类 | 公开类型与函数 |
| --- | --- |
| 错误与常量时间 | `ERROR_DOMAIN`、`ERR_*`、`ct_equal`、`ct_is_zero`、`ct_select_u8` / `u32` / `u64`、`ct_copy_if`、`ct_lookup_u8`、`secure_zero_bytes`、`secure_zero` |
| SHA-2 / SHA-3 / Keccak | `Sha224`、`Sha256`、`Sha384`、`Sha512`、`Sha512_256`、`Sha3_224`、`Sha3_256`、`Sha3_384`、`Sha3_512`、`Keccak256`、`Shake128`、`Shake256` |
| BLAKE 系列 | `Blake2b`、`Blake2s`、`Blake3`、`Blake3Output` |
| 遗留哈希（仅兼容） | `Md5`、`Sha1` |
| 校验和与快哈希（非加密） | `Crc32`、`Crc32c`、`Crc64`、`Crc64Iso`、`Adler32`、`Fnv1a32`、`Fnv1a64`、`XxHash32`、`XxHash64`、`XxHash3`、`XxHash3_128` |
| 消息认证码（MAC） | `HmacSha1`、`HmacSha256`、`HmacSha384`、`HmacSha512`、`Poly1305`、`Aes128Cmac`、`Aes256Cmac` |
| 密钥与口令派生（KDF） | `HkdfSha256`、`HkdfSha384`、`HkdfSha512`、`Pbkdf2Sha1`、`Pbkdf2Sha256`、`Pbkdf2Sha512`、`Scrypt`（`ScryptParams`）、`Argon2` / `Argon2id`（`Argon2Mode`、`Argon2Params`）、`Bcrypt` |
| 流密码与 ChaCha AEAD | `ChaCha20`、`XChaCha20`、`ChaCha20Poly1305`、`XChaCha20Poly1305` |
| AES 分组、模式与 AEAD | `Aes128`、`Aes192`、`Aes256`、`Aes128Ctr`、`Aes192Ctr`、`Aes256Ctr`、`Aes128Cbc`、`Aes256Cbc`、`pkcs7_pad`、`pkcs7_unpad`、`Aes128KeyWrap`、`Aes256KeyWrap`、`Aes128Gcm`、`Aes192Gcm`、`Aes256Gcm`、`Aes128GcmSiv`、`Aes256GcmSiv` |
| 伪随机数生成器 | CSPRNG：`ChaCha20Rng`、`ChaCha12Rng`、`ChaCha8Rng`；非加密高速 PRNG：`SplitMix64`、`Xoshiro256PlusPlus`、`Xoshiro256StarStar`、`Pcg32`、`Pcg64` |
| 概率分布采样 | `sample_standard_normal_f64` / `f32`、`sample_normal_f64` / `f32`、`sample_standard_exp_f64` / `f32`、`sample_exp_f64` / `f32`、`sample_bernoulli`、`sample_weighted_u64` / `f64`、`WeightedAliasTable` |
| 椭圆曲线（ECC） | Curve25519：`X25519`、`X25519Keypair`、`Ed25519`、`Ed25519Keypair`；NIST：`P256`、`P256Keypair`、`P384`、`P384Keypair`；`Secp256k1`、`Secp256k1Keypair`（ECDH / ECDSA / BIP-340 Schnorr） |
| 后量子密钥封装（NIST FIPS 203） | `MlKem512`（`MlKem512Keypair`、`MlKem512Encaps`）、`MlKem768`（`MlKem768Keypair`、`MlKem768Encaps`）、`MlKem1024`（`MlKem1024Keypair`、`MlKem1024Encaps`） |
| RSA（RFC 8017） | `Rsa`、`RsaPublicKey`、`RsaPrivateKey`、`RsaHash`（PKCS#1 v1.5、PSS、OAEP 与 1024–4096 位密钥生成） |

## Index

### Types

| Name | Kind | Summary |
| --- | --- | --- |
| [`Adler32`](#struct-adler32) | `struct` | Adler-32 流式校验和状态（RFC 1950 / zlib，非密码学）。 |
| [`Aes128`](#struct-aes128) | `struct` | AES-128 常量时间分组密码（FIPS 197，16 字节密钥，16 字节分组，零查找表）。 |
| [`Aes128Cbc`](#struct-aes128cbc) | `struct` | AES-128-CBC 分组加密模式（NIST SP 800-38A）。 |
| [`Aes128Cmac`](#struct-aes128cmac) | `struct` | AES-128-CMAC 消息认证码状态（RFC 4493 / NIST SP 800-38B）。 |
| [`Aes128Ctr`](#struct-aes128ctr) | `struct` | AES-128-CTR 流密码模式（NIST SP 800-38A，大端 128 位计数器）。 |
| [`Aes128Gcm`](#struct-aes128gcm) | `struct` | AES-128-GCM 认证加密器（NIST SP 800-38D，16 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`Aes128GcmSiv`](#struct-aes128gcmsiv) | `struct` | AES-128-GCM-SIV 抗 Nonce 重用认证加密器（RFC 8452，16 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`Aes128KeyWrap`](#struct-aes128keywrap) | `struct` | AES-128 密钥包装算法（RFC 3394）。 |
| [`Aes192`](#struct-aes192) | `struct` | AES-192 常量时间分组密码（FIPS 197，24 字节密钥，16 字节分组，零查找表）。 |
| [`Aes192Ctr`](#struct-aes192ctr) | `struct` | AES-192-CTR 流密码模式（NIST SP 800-38A）。 |
| [`Aes192Gcm`](#struct-aes192gcm) | `struct` | AES-192-GCM 认证加密器（NIST SP 800-38D，24 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`Aes256`](#struct-aes256) | `struct` | AES-256 常量时间分组密码（FIPS 197，32 字节密钥，16 字节分组，零查找表）。 |
| [`Aes256Cbc`](#struct-aes256cbc) | `struct` | AES-256-CBC 分组加密模式（NIST SP 800-38A）。 |
| [`Aes256Cmac`](#struct-aes256cmac) | `struct` | AES-256-CMAC 消息认证码状态（NIST SP 800-38B）。 |
| [`Aes256Ctr`](#struct-aes256ctr) | `struct` | AES-256-CTR 流密码模式（NIST SP 800-38A）。 |
| [`Aes256Gcm`](#struct-aes256gcm) | `struct` | AES-256-GCM 认证加密器（NIST SP 800-38D，32 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`Aes256GcmSiv`](#struct-aes256gcmsiv) | `struct` | AES-256-GCM-SIV 抗 Nonce 重用认证加密器（RFC 8452，32 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`Aes256KeyWrap`](#struct-aes256keywrap) | `struct` | AES-256 密钥包装算法（RFC 3394）。 |
| [`Argon2`](#struct-argon2) | `struct` | Argon2 内存困难口令密钥派生算法（RFC 9106 v1.3）。 |
| [`Argon2Mode`](#enum-argon2mode) | `enum` | Argon2 算法变体模式（RFC 9106）。 |
| [`Argon2Params`](#struct-argon2params) | `struct` | Argon2 参数配置（RFC 9106，版本 `0x13`）。 |
| [`Argon2id`](#struct-argon2id) | `struct` | Argon2id 便捷入口（RFC 9106 默认推荐变体）。 |
| [`Bcrypt`](#struct-bcrypt) | `struct` | Bcrypt 口令哈希算法（OpenBSD `$2b$` / Eksblowfish，零堆分配）。 |
| [`Blake2b`](#struct-blake2b) | `struct` | BLAKE2b 流式哈希与密钥 MAC 状态（RFC 7693）。 |
| [`Blake2s`](#struct-blake2s) | `struct` | BLAKE2s 流式哈希与密钥 MAC 状态（RFC 7693）。 |
| [`Blake3`](#struct-blake3) | `struct` | BLAKE3 流式哈希 / Keyed MAC / KDF 状态。 |
| [`Blake3Output`](#struct-blake3output) | `struct` | BLAKE3 可寻址可扩展输出（XOF）读取器，由 `Blake3::finish_xof` 返回。 |
| [`ChaCha12Rng`](#struct-chacha12rng) | `struct` | 基于 ChaCha12 的高速密码学安全伪随机数生成器（12 轮，32 字节种子，对接 `core::Random`）。 |
| [`ChaCha20`](#struct-chacha20) | `struct` | ChaCha20 流密码状态（RFC 8439，32 字节密钥，12 字节 Nonce，32 位块计数器）。 |
| [`ChaCha20Poly1305`](#struct-chacha20poly1305) | `struct` | ChaCha20-Poly1305 认证加密器（RFC 8439，32 字节密钥，12 字节 Nonce，16 字节标签）。 |
| [`ChaCha20Rng`](#struct-chacha20rng) | `struct` | 基于 ChaCha20 的密码学安全伪随机数生成器（CSPRNG，32 字节种子，对接 `core::Random`）。 |
| [`ChaCha8Rng`](#struct-chacha8rng) | `struct` | 基于 ChaCha8 的超高速密码学伪随机数生成器（8 轮，32 字节种子，对接 `core::Random`）。 |
| [`Crc32`](#struct-crc32) | `struct` | CRC-32（IEEE 802.3 / zlib / PNG / gzip）流式校验和状态（非密码学）。 |
| [`Crc32c`](#struct-crc32c) | `struct` | CRC-32C（Castagnoli / iSCSI / HTTP3 / RocksDB / ext4）流式校验和状态（非密码学）。 |
| [`Crc64`](#struct-crc64) | `struct` | CRC-64/XZ（ECMA-182 反射多项式 `0xC96C5795D7870F42`，与 Go `crc64.ECMA` / xz 一致）流式校验器（非密码学）。 |
| [`Crc64Iso`](#struct-crc64iso) | `struct` | CRC-64/ISO（ISO-3309 反射多项式 `0xD800000000000000`，与 Go `crc64.ISO` 一致）流式校验器（非密码学）。 |
| [`Ed25519`](#struct-ed25519) | `struct` | Ed25519 椭圆曲线数字签名算法（RFC 8032）。 |
| [`Ed25519Keypair`](#struct-ed25519keypair) | `struct` | Ed25519 密钥对（32 字节种子与 32 字节公钥）。 |
| [`Fnv1a32`](#struct-fnv1a32) | `struct` | FNV-1a 32 位流式非密码学哈希器。 |
| [`Fnv1a64`](#struct-fnv1a64) | `struct` | FNV-1a 64 位流式非密码学哈希器。 |
| [`HkdfSha256`](#struct-hkdfsha256) | `struct` | HKDF-SHA256 密钥派生算法（RFC 5869）。 |
| [`HkdfSha384`](#struct-hkdfsha384) | `struct` | HKDF-SHA384 密钥派生算法（RFC 5869）。 |
| [`HkdfSha512`](#struct-hkdfsha512) | `struct` | HKDF-SHA512 密钥派生算法（RFC 5869）。 |
| [`HmacSha1`](#struct-hmacsha1) | `struct` | HMAC-SHA1 消息认证码状态（RFC 2104，常用于 TOTP/HOTP 与旧协议兼容）。 |
| [`HmacSha256`](#struct-hmacsha256) | `struct` | HMAC-SHA256 消息认证码状态（RFC 2104 / RFC 4231）。 |
| [`HmacSha384`](#struct-hmacsha384) | `struct` | HMAC-SHA384 消息认证码状态（RFC 2104 / RFC 4231）。 |
| [`HmacSha512`](#struct-hmacsha512) | `struct` | HMAC-SHA512 消息认证码状态（RFC 2104 / RFC 4231）。 |
| [`Keccak256`](#struct-keccak256) | `struct` | 原始 Keccak-256 流式哈希状态（使用填充字节 `0x01`，兼容以太坊等协议）。 |
| [`Md5`](#struct-md5) | `struct` | MD5 流式哈希状态（RFC 1321）。 |
| [`MlKem1024`](#struct-mlkem1024) | `struct` | 后量子密钥封装算法 ML-KEM-1024（NIST FIPS 203，原 Kyber-1024）。 |
| [`MlKem1024Encaps`](#struct-mlkem1024encaps) | `struct` | ML-KEM-1024 封装结果（密文与 32 字节共享密钥）。 |
| [`MlKem1024Keypair`](#struct-mlkem1024keypair) | `struct` | ML-KEM-1024 密钥对（NIST FIPS 203，安全等级 5）。 |
| [`MlKem512`](#struct-mlkem512) | `struct` | 后量子密钥封装算法 ML-KEM-512（NIST FIPS 203，原 Kyber-512）。 |
| [`MlKem512Encaps`](#struct-mlkem512encaps) | `struct` | ML-KEM-512 封装结果（密文与 32 字节共享密钥）。 |
| [`MlKem512Keypair`](#struct-mlkem512keypair) | `struct` | ML-KEM-512 密钥对（NIST FIPS 203，安全等级 1）。 |
| [`MlKem768`](#struct-mlkem768) | `struct` | 后量子密钥封装算法 ML-KEM-768（NIST FIPS 203，原 Kyber-768）。 |
| [`MlKem768Encaps`](#struct-mlkem768encaps) | `struct` | ML-KEM-768 封装结果（密文与 32 字节共享密钥）。 |
| [`MlKem768Keypair`](#struct-mlkem768keypair) | `struct` | ML-KEM-768 密钥对（NIST FIPS 203，安全等级 3，现代 TLS 1.3 默认推荐）。 |
| [`P256`](#struct-p256) | `struct` | NIST P-256（`secp256r1`）椭圆曲线 ECDH 与 ECDSA 算法（FIPS 186-5 / RFC 6979）。 |
| [`P256Keypair`](#struct-p256keypair) | `struct` | NIST P-256（`secp256r1`）密钥对（32 字节私钥与 65 字节未压缩 SEC 1 公钥）。 |
| [`P384`](#struct-p384) | `struct` | NIST P-384（`secp384r1`）椭圆曲线 ECDH 与 ECDSA 算法（FIPS 186-5 / RFC 6979）。 |
| [`P384Keypair`](#struct-p384keypair) | `struct` | NIST P-384（`secp384r1`）密钥对（48 字节私钥与 97 字节未压缩 SEC 1 公钥）。 |
| [`Pbkdf2Sha1`](#struct-pbkdf2sha1) | `struct` | PBKDF2-HMAC-SHA1 密钥派生算法（RFC 2898 / RFC 6070，主要用于兼容 WPA2 / 旧协议）。 |
| [`Pbkdf2Sha256`](#struct-pbkdf2sha256) | `struct` | PBKDF2-HMAC-SHA256 密钥派生算法（RFC 8018）。 |
| [`Pbkdf2Sha512`](#struct-pbkdf2sha512) | `struct` | PBKDF2-HMAC-SHA512 密钥派生算法（RFC 8018）。 |
| [`Pcg32`](#struct-pcg32) | `struct` | PCG32（PCG-XSH-RR 64/32）非密码学伪随机数生成器（支持多流 ID，对接 `core::Random`）。 |
| [`Pcg64`](#struct-pcg64) | `struct` | PCG64（PCG-XSL-RR 128/64）非密码学伪随机数生成器（基于 `u64::mul_hi` 硬件 128 位 LCG，对接 `core::Random`）。 |
| [`Poly1305`](#struct-poly1305) | `struct` | Poly1305 一次性消息认证码状态（RFC 8439）。 |
| [`Rsa`](#struct-rsa) | `struct` | RSA 签名、验签、加密与解密算法命名空间（RFC 8017）。 |
| [`RsaHash`](#enum-rsahash) | `enum` | RSA 签名与 OAEP 加密所用的底层密码学哈希算法。 |
| [`RsaPrivateKey`](#struct-rsaprivatekey) | `struct` | RSA 私钥（最高支持 4096 位模数，支持 CRT 加速与 Bellcore 故障注入校验；销毁前请调用 `secure_zero`）。 |
| [`RsaPublicKey`](#struct-rsapublickey) | `struct` | RSA 公钥（最高支持 4096 位模数，栈上值类型，零堆分配）。 |
| [`Scrypt`](#struct-scrypt) | `struct` | Scrypt 内存困难口令密钥派生算法（RFC 7914）。 |
| [`ScryptParams`](#struct-scryptparams) | `struct` | Scrypt 参数配置（RFC 7914）。 |
| [`Secp256k1`](#struct-secp256k1) | `struct` | `secp256k1` 椭圆曲线 ECDH、ECDSA（RFC 6979 + BIP-62 低 S 规范化）与 BIP-340 Schnorr 签名算法。 |
| [`Secp256k1Keypair`](#struct-secp256k1keypair) | `struct` | `secp256k1` 密钥对（32 字节私钥与 65 字节未压缩 SEC 1 公钥）。 |
| [`Sha1`](#struct-sha1) | `struct` | SHA-1 流式哈希状态（FIPS 180-4）。 |
| [`Sha224`](#struct-sha224) | `struct` | SHA-224 流式哈希状态（FIPS 180-4）。 |
| [`Sha256`](#struct-sha256) | `struct` | SHA-256 流式哈希状态（FIPS 180-4）。 |
| [`Sha384`](#struct-sha384) | `struct` | SHA-384 流式哈希状态（FIPS 180-4）。 |
| [`Sha3_224`](#struct-sha3_224) | `struct` | SHA3-224 流式哈希状态（FIPS 202）。 |
| [`Sha3_256`](#struct-sha3_256) | `struct` | SHA3-256 流式哈希状态（FIPS 202）。 |
| [`Sha3_384`](#struct-sha3_384) | `struct` | SHA3-384 流式哈希状态（FIPS 202）。 |
| [`Sha3_512`](#struct-sha3_512) | `struct` | SHA3-512 流式哈希状态（FIPS 202）。 |
| [`Sha512`](#struct-sha512) | `struct` | SHA-512 流式哈希状态（FIPS 180-4）。 |
| [`Sha512_256`](#struct-sha512_256) | `struct` | SHA-512/256 流式哈希状态（FIPS 180-4，在 64 位平台上通常快于 SHA-256 且天然免疫长度扩展攻击）。 |
| [`Shake128`](#struct-shake128) | `struct` | SHAKE128 可扩展输出函数（XOF，FIPS 202）。 |
| [`Shake256`](#struct-shake256) | `struct` | SHAKE256 可扩展输出函数（XOF，FIPS 202）。 |
| [`SplitMix64`](#struct-splitmix64) | `struct` | SplitMix64 非密码学 64 位伪随机数生成器（常用于种子展开与轻量模拟，对接 `core::Random`）。 |
| [`WeightedAliasTable`](#struct-weightedaliastable) | `struct` | 基于 Vose Alias Method 的 `O(1)` 离散加权采样表（显式 `core::Allocator`）。 |
| [`X25519`](#struct-x25519) | `struct` | X25519 椭圆曲线密钥交换算法（RFC 7748）。 |
| [`X25519Keypair`](#struct-x25519keypair) | `struct` | X25519 密钥对（32 字节私钥与 32 字节公钥）。 |
| [`XChaCha20`](#struct-xchacha20) | `struct` | XChaCha20 扩展 Nonce 流密码状态（32 字节密钥，24 字节 Nonce，适合随机 Nonce 场景）。 |
| [`XChaCha20Poly1305`](#struct-xchacha20poly1305) | `struct` | XChaCha20-Poly1305 扩展 Nonce 认证加密器（32 字节密钥，24 字节 Nonce，16 字节标签，可安全使用随机 Nonce）。 |
| [`Xoshiro256PlusPlus`](#struct-xoshiro256plusplus) | `struct` | Xoshiro256++ 高速非密码学伪随机数生成器（周期 `2^256 - 1`，全 64 位统计质量极佳，对接 `core::Random`）。 |
| [`Xoshiro256StarStar`](#struct-xoshiro256starstar) | `struct` | `Xoshiro256**` 高速非密码学伪随机数生成器（周期 `2^256 - 1`，对接 `core::Random`）。 |
| [`XxHash3`](#struct-xxhash3) | `struct` | XXH3 64 位高速非密码学流式哈希器（基于 `u64::mul_hi` 硬件加速）。 |
| [`XxHash32`](#struct-xxhash32) | `struct` | XXH32 32 位高速非密码学流式哈希器。 |
| [`XxHash3_128`](#struct-xxhash3_128) | `struct` | XXH3 128 位高速非密码学流式哈希器（输出 16 字节大端规范摘要）。 |
| [`XxHash64`](#struct-xxhash64) | `struct` | XXH64 64 位高速非密码学流式哈希器。 |

### Constants

| Name | Summary |
| --- | --- |
| [`ERROR_DOMAIN`](#error_domain) | `ae/crypto` 专属错误域。 |
| [`ERR_AUTH_FAILED`](#err_auth_failed) | 认证标签或 MAC 校验失败。 |
| [`ERR_BUFFER_TOO_SMALL`](#err_buffer_too_small) | 目标输出缓冲区容量不足。 |
| [`ERR_INVALID_INPUT_LEN`](#err_invalid_input_len) | 输入数据长度不符合分组或协议要求。 |
| [`ERR_INVALID_IV_LEN`](#err_invalid_iv_len) | IV 长度不符合算法要求。 |
| [`ERR_INVALID_KEY_LEN`](#err_invalid_key_len) | 密钥长度不符合算法要求。 |
| [`ERR_INVALID_NONCE_LEN`](#err_invalid_nonce_len) | Nonce 长度不符合算法要求。 |
| [`ERR_INVALID_PADDING`](#err_invalid_padding) | 填充格式非法（如 PKCS#7 解填充失败）。 |
| [`ERR_INVALID_PARAM`](#err_invalid_param) | 算法参数超出合法范围。 |
| [`ERR_INVALID_PUBLIC_KEY`](#err_invalid_public_key) | 公钥编码非法或不在合法群内。 |
| [`ERR_INVALID_SIGNATURE`](#err_invalid_signature) | 数字签名校验失败或签名编码非法。 |
| [`ERR_LOW_ORDER_POINT`](#err_low_order_point) | 椭圆曲线密钥交换结果退化为低阶点（全零共享密钥）。 |
| [`ERR_OUTPUT_TOO_LONG`](#err_output_too_long) | 请求的派生或输出长度超出算法规范上限。 |
| [`ERR_OUT_OF_MEMORY`](#err_out_of_memory) | 动态内存分配失败。 |

### Functions

| Name | Summary |
| --- | --- |
| [`ct_copy_if`](#ct_copy_if) | 常量时间条件拷贝：当 `cond` 为 `true` 时将 `src` 覆盖到 `dst`，否则保持 `dst` 不变。 要求 `dst.len == src.len`，否则触发 `trap`。 |
| [`ct_equal`](#ct_equal) | 以常量时间比较两个字节切片是否逐字节相等。 长度不等时直接返回 `false`；长度相等时完整扫描全部字节，避免时序侧信道泄露。 |
| [`ct_is_zero`](#ct_is_zero) | 以常量时间判断字节切片是否全为零字节（空切片返回 `true`）。 |
| [`ct_lookup_u8`](#ct_lookup_u8) | 常量时间字节表查找：完整扫描 `table` 并返回 `table[index]`，避免依赖秘密下标的缓存时序泄露。 当 `index >= table.len` 时返回 `0_u8`。 |
| [`ct_select_u32`](#ct_select_u32) | 常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。 |
| [`ct_select_u64`](#ct_select_u64) | 常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。 |
| [`ct_select_u8`](#ct_select_u8) | 常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。 |
| [`pkcs7_pad`](#pkcs7_pad) | 对输入切片执行 PKCS#7 填充（`block_size` 须满足 `1 <= block_size <= 255`），写入 `dst` 并返回填充后总长度。 |
| [`pkcs7_unpad`](#pkcs7_unpad) | 以常量时间校验并移除 PKCS#7 填充（`block_size` 须满足 `1 <= block_size <= 255`），返回去除填充后的有效前缀切片。 |
| [`sample_bernoulli`](#sample_bernoulli) | 按伯努利分布 `Bernoulli(p)` 采样：以概率 `p` 返回 `true`。 |
| [`sample_exp_f32`](#sample_exp_f32) | 按速率参数 `lambda` 的指数分布 `Exp(lambda)` 采样一个 `f32`（均值为 `1 / lambda`）。 |
| [`sample_exp_f64`](#sample_exp_f64) | 按速率参数 `lambda` 的指数分布 `Exp(lambda)` 采样一个 `f64`（均值为 `1 / lambda`）。 |
| [`sample_normal_f32`](#sample_normal_f32) | 按正态分布 `N(mean, stddev^2)` 采样一个 `f32`。 |
| [`sample_normal_f64`](#sample_normal_f64) | 按正态分布 `N(mean, stddev^2)` 采样一个 `f64`。 |
| [`sample_standard_exp_f32`](#sample_standard_exp_f32) | 按标准指数分布 `Exp(1)` 采样一个 `f32`。 |
| [`sample_standard_exp_f64`](#sample_standard_exp_f64) | 按标准指数分布 `Exp(1)` 采样一个 `f64`（逆变换法 `-ln(1 - U)`）。 |
| [`sample_standard_normal_f32`](#sample_standard_normal_f32) | 按标准正态分布 `N(0, 1)` 采样一个 `f32`。 |
| [`sample_standard_normal_f64`](#sample_standard_normal_f64) | 按标准正态分布 `N(0, 1)` 采样一个 `f64`（Marsaglia 极坐标法）。 |
| [`sample_weighted_f64`](#sample_weighted_f64) | 按非负浮点权重切片 `weights` 执行离散加权采样，返回命中下标（零堆分配，`O(n)`）。 |
| [`sample_weighted_u64`](#sample_weighted_u64) | 按非负整数权重切片 `weights` 执行无偏离散加权采样，返回命中下标（零堆分配，`O(n)`）。 |
| [`secure_zero`](#secure_zero) | 使用易失写入与编译器屏障安全清零任意完整类型对象（含结构体填充字节）。 |
| [`secure_zero_bytes`](#secure_zero_bytes) | 使用易失写入与编译器屏障安全清零字节切片，防止优化器移除敏感数据擦除。 |

## Types

### `struct Adler32`

```ae
@public
struct Adler32 {
    // private fields
}
```

Adler-32 流式校验和状态（RFC 1950 / zlib，非密码学）。

#### `Adler32::finish`

```ae
@public
func Adler32::finish(h: &readonly Adler32): u32
```

返回当前 Adler-32 校验值（不修改状态）。

#### `Adler32::hash`

```ae
@public
func Adler32::hash(data: Slice$[u8]): u32
```

一次性计算输入切片的 Adler-32 校验值。

#### `Adler32::make`

```ae
@public
func Adler32::make(): Adler32
```

构造初始 Adler-32 校验器（`a = 1, b = 0`）。

#### `Adler32::reset`

```ae
@public
func Adler32::reset(h: &Adler32)
```

重置 Adler-32 状态。

#### `Adler32::update`

```ae
@public
func Adler32::update(h: &Adler32, data: Slice$[u8])
```

向 Adler-32 追加字节数据。

#### `Adler32::write`

```ae
@public
func Adler32::write(h: &Adler32, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 Adler-32 校验器。

### `struct Aes128`

```ae
@public
struct Aes128 {
    // private fields
}
```

AES-128 常量时间分组密码（FIPS 197，16 字节密钥，16 字节分组，零查找表）。

#### `Aes128::BLOCK_SIZE`

```ae
@public
let Aes128::BLOCK_SIZE: usize = 16u;
```

AES-128 分组长度（16 字节）。

#### `Aes128::KEY_SIZE`

```ae
@public
let Aes128::KEY_SIZE: usize = 16u;
```

AES-128 密钥长度（16 字节）。

#### `Aes128::decrypt_block`

```ae
@public
func Aes128::decrypt_block(c: &readonly Aes128, block: [16u]u8): [16u]u8
```

解密单个 16 字节分组。

#### `Aes128::encrypt_block`

```ae
@public
func Aes128::encrypt_block(c: &readonly Aes128, block: [16u]u8): [16u]u8
```

加密单个 16 字节分组。

#### `Aes128::make`

```ae
@public
func Aes128::make(key: [16u]u8): Aes128
```

使用 16 字节密钥构造 AES-128 分组密码器。

### `struct Aes128Cbc`

```ae
@public
struct Aes128Cbc {
    // private fields
}
```

AES-128-CBC 分组加密模式（NIST SP 800-38A）。

> 安全提示：CBC 模式本身不含消息认证，仅用于兼容旧格式或与独立 MAC（Encrypt-then-MAC）联用；新协议请优先使用 `Aes128Gcm`。

#### `Aes128Cbc::IV_SIZE`

```ae
@public
let Aes128Cbc::IV_SIZE: usize = 16u;
```

AES-128-CBC IV 长度（16 字节）。

#### `Aes128Cbc::KEY_SIZE`

```ae
@public
let Aes128Cbc::KEY_SIZE: usize = 16u;
```

AES-128-CBC 密钥长度（16 字节）。

#### `Aes128Cbc::decrypt_blocks`

```ae
@public
func Aes128Cbc::decrypt_blocks(c: &readonly Aes128Cbc, iv: [16u]u8, data: MutSlice$[u8]): Status$[Error]
```

原地解密整分组对齐的数据（要求 `data.len % 16 == 0`）。

#### `Aes128Cbc::encrypt_blocks`

```ae
@public
func Aes128Cbc::encrypt_blocks(c: &readonly Aes128Cbc, iv: [16u]u8, data: MutSlice$[u8]): Status$[Error]
```

原地加密整分组对齐的数据（要求 `data.len % 16 == 0`）。

#### `Aes128Cbc::make`

```ae
@public
func Aes128Cbc::make(key: [16u]u8): Aes128Cbc
```

使用 16 字节密钥构造 AES-128-CBC 加密器。

### `struct Aes128Cmac`

```ae
@public
struct Aes128Cmac {
    // private fields
}
```

AES-128-CMAC 消息认证码状态（RFC 4493 / NIST SP 800-38B）。

#### `Aes128Cmac::KEY_SIZE`

```ae
@public
let Aes128Cmac::KEY_SIZE: usize = 16u;
```

AES-128-CMAC 密钥长度（16 字节）。

#### `Aes128Cmac::TAG_SIZE`

```ae
@public
let Aes128Cmac::TAG_SIZE: usize = 16u;
```

AES-128-CMAC 标签长度（16 字节）。

#### `Aes128Cmac::finish`

```ae
@public
func Aes128Cmac::finish(m: &readonly Aes128Cmac): [16u]u8
```

计算 16 字节 AES-128-CMAC 标签（不修改状态）。

#### `Aes128Cmac::mac`

```ae
@public
func Aes128Cmac::mac(key: [16u]u8, data: Slice$[u8]): [16u]u8
```

一次性计算 AES-128-CMAC 标签。

#### `Aes128Cmac::make`

```ae
@public
func Aes128Cmac::make(key: [16u]u8): Aes128Cmac
```

使用 16 字节密钥构造 AES-128-CMAC 认证器。

#### `Aes128Cmac::update`

```ae
@public
func Aes128Cmac::update(m: &Aes128Cmac, data: Slice$[u8])
```

向 AES-128-CMAC 追加消息字节。

#### `Aes128Cmac::verify`

```ae
@public
func Aes128Cmac::verify(key: [16u]u8, data: Slice$[u8], expected_tag: [16u]u8): bool
```

以常量时间验证 AES-128-CMAC 标签。

#### `Aes128Cmac::write`

```ae
@public
func Aes128Cmac::write(m: &Aes128Cmac, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 AES-128-CMAC。

### `struct Aes128Ctr`

```ae
@public
struct Aes128Ctr {
    // private fields
}
```

AES-128-CTR 流密码模式（NIST SP 800-38A，大端 128 位计数器）。

> 安全提示：CTR 模式不提供消息完整性保护，生产环境请优先使用 `Aes128Gcm` 或 `ChaCha20Poly1305`。

#### `Aes128Ctr::IV_SIZE`

```ae
@public
let Aes128Ctr::IV_SIZE: usize = 16u;
```

AES-128-CTR 初始计数器（IV）长度（16 字节）。

#### `Aes128Ctr::KEY_SIZE`

```ae
@public
let Aes128Ctr::KEY_SIZE: usize = 16u;
```

AES-128-CTR 密钥长度（16 字节）。

#### `Aes128Ctr::apply_keystream`

```ae
@public
func Aes128Ctr::apply_keystream(c: &Aes128Ctr, data: MutSlice$[u8])
```

将 AES-128-CTR 密钥流原地异或到 `data`。

#### `Aes128Ctr::make`

```ae
@public
func Aes128Ctr::make(key: [16u]u8, iv: [16u]u8): Aes128Ctr
```

使用 16 字节密钥与 16 字节初始计数器构造 AES-128-CTR 流密码。

#### `Aes128Ctr::xor_bytes`

```ae
@public
func Aes128Ctr::xor_bytes(c: &Aes128Ctr, src: Slice$[u8], dst: MutSlice$[u8])
```

将 `src` 与 AES-128-CTR 密钥流异或并写入 `dst`（要求 `dst.len == src.len`）。

### `struct Aes128Gcm`

```ae
@public
struct Aes128Gcm {
    // private fields
}
```

AES-128-GCM 认证加密器（NIST SP 800-38D，16 字节密钥，12 字节 Nonce，16 字节标签）。

#### `Aes128Gcm::KEY_SIZE`

```ae
@public
let Aes128Gcm::KEY_SIZE: usize = 16u;
```

AES-128-GCM 密钥长度（16 字节）。

#### `Aes128Gcm::NONCE_SIZE`

```ae
@public
let Aes128Gcm::NONCE_SIZE: usize = 12u;
```

AES-128-GCM Nonce 长度（12 字节）。

#### `Aes128Gcm::TAG_SIZE`

```ae
@public
let Aes128Gcm::TAG_SIZE: usize = 16u;
```

AES-128-GCM 标签长度（16 字节）。

#### `Aes128Gcm::make`

```ae
@public
func Aes128Gcm::make(key: [16u]u8): Aes128Gcm
```

使用 16 字节密钥构造 AES-128-GCM 认证加密器。

#### `Aes128Gcm::open`

```ae
@public
func Aes128Gcm::open(aead: &readonly Aes128Gcm, nonce: [12u]u8, ad: Slice$[u8], ciphertext_and_tag: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

校验并解密 `ciphertext_and_tag` 到 `dst`。

#### `Aes128Gcm::open_in_place`

```ae
@public
func Aes128Gcm::open_in_place(aead: &readonly Aes128Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8], tag: [16u]u8): Status$[Error]
```

先校验认证标签再原地解密 `buffer`；校验失败返回 `ERR_AUTH_FAILED` 且不修改 `buffer`。

#### `Aes128Gcm::seal`

```ae
@public
func Aes128Gcm::seal(aead: &readonly Aes128Gcm, nonce: [12u]u8, ad: Slice$[u8], plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`。

#### `Aes128Gcm::seal_in_place`

```ae
@public
func Aes128Gcm::seal_in_place(aead: &readonly Aes128Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8]): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Aes128GcmSiv`

```ae
@public
struct Aes128GcmSiv {
    // private fields
}
```

AES-128-GCM-SIV 抗 Nonce 重用认证加密器（RFC 8452，16 字节密钥，12 字节 Nonce，16 字节标签）。

#### `Aes128GcmSiv::KEY_SIZE`

```ae
@public
let Aes128GcmSiv::KEY_SIZE: usize = 16u;
```

AES-128-GCM-SIV 密钥长度（16 字节）。

#### `Aes128GcmSiv::NONCE_SIZE`

```ae
@public
let Aes128GcmSiv::NONCE_SIZE: usize = 12u;
```

AES-128-GCM-SIV Nonce 长度（12 字节）。

#### `Aes128GcmSiv::TAG_SIZE`

```ae
@public
let Aes128GcmSiv::TAG_SIZE: usize = 16u;
```

AES-128-GCM-SIV 标签长度（16 字节）。

#### `Aes128GcmSiv::make`

```ae
@public
func Aes128GcmSiv::make(key: [16u]u8): Aes128GcmSiv
```

使用 16 字节密钥构造 AES-128-GCM-SIV 认证加密器。

#### `Aes128GcmSiv::open`

```ae
@public
func Aes128GcmSiv::open(aead: &readonly Aes128GcmSiv, nonce: [12u]u8, ad: Slice$[u8], ciphertext_and_tag: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

校验并解密 `ciphertext_and_tag` 到 `dst`。

#### `Aes128GcmSiv::open_in_place`

```ae
@public
func Aes128GcmSiv::open_in_place(
    aead: &readonly Aes128GcmSiv,
    nonce: [12u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8],
    tag: [16u]u8
): Status$[Error]
```

解密并常量时间校验 16 字节认证标签；校验失败时立即清零 `buffer` 并返回 `ERR_AUTH_FAILED`。

#### `Aes128GcmSiv::seal`

```ae
@public
func Aes128GcmSiv::seal(aead: &readonly Aes128GcmSiv, nonce: [12u]u8, ad: Slice$[u8], plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`。

#### `Aes128GcmSiv::seal_in_place`

```ae
@public
func Aes128GcmSiv::seal_in_place(aead: &readonly Aes128GcmSiv, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8]): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Aes128KeyWrap`

```ae
@public
struct Aes128KeyWrap;
```

AES-128 密钥包装算法（RFC 3394）。

#### `Aes128KeyWrap::unwrap`

```ae
@public
func Aes128KeyWrap::unwrap(kek: [16u]u8, ciphertext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

使用 16 字节 KEK 解包并常量时间校验完整性（失败时清零 `dst` 并返回 `ERR_AUTH_FAILED`）。

#### `Aes128KeyWrap::wrap`

```ae
@public
func Aes128KeyWrap::wrap(kek: [16u]u8, plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

使用 16 字节 KEK 包装密钥明文（要求 `plaintext.len >= 16` 且为 8 字节倍数，`dst.len == plaintext.len + 8`）。

### `struct Aes192`

```ae
@public
struct Aes192 {
    // private fields
}
```

AES-192 常量时间分组密码（FIPS 197，24 字节密钥，16 字节分组，零查找表）。

#### `Aes192::BLOCK_SIZE`

```ae
@public
let Aes192::BLOCK_SIZE: usize = 16u;
```

AES-192 分组长度（16 字节）。

#### `Aes192::KEY_SIZE`

```ae
@public
let Aes192::KEY_SIZE: usize = 24u;
```

AES-192 密钥长度（24 字节）。

#### `Aes192::decrypt_block`

```ae
@public
func Aes192::decrypt_block(c: &readonly Aes192, block: [16u]u8): [16u]u8
```

解密单个 16 字节分组。

#### `Aes192::encrypt_block`

```ae
@public
func Aes192::encrypt_block(c: &readonly Aes192, block: [16u]u8): [16u]u8
```

加密单个 16 字节分组。

#### `Aes192::make`

```ae
@public
func Aes192::make(key: [24u]u8): Aes192
```

使用 24 字节密钥构造 AES-192 分组密码器。

### `struct Aes192Ctr`

```ae
@public
struct Aes192Ctr {
    // private fields
}
```

AES-192-CTR 流密码模式（NIST SP 800-38A）。

#### `Aes192Ctr::IV_SIZE`

```ae
@public
let Aes192Ctr::IV_SIZE: usize = 16u;
```

AES-192-CTR 初始计数器（IV）长度（16 字节）。

#### `Aes192Ctr::KEY_SIZE`

```ae
@public
let Aes192Ctr::KEY_SIZE: usize = 24u;
```

AES-192-CTR 密钥长度（24 字节）。

#### `Aes192Ctr::apply_keystream`

```ae
@public
func Aes192Ctr::apply_keystream(c: &Aes192Ctr, data: MutSlice$[u8])
```

将 AES-192-CTR 密钥流原地异或到 `data`。

#### `Aes192Ctr::make`

```ae
@public
func Aes192Ctr::make(key: [24u]u8, iv: [16u]u8): Aes192Ctr
```

使用 24 字节密钥与 16 字节初始计数器构造 AES-192-CTR 流密码。

#### `Aes192Ctr::xor_bytes`

```ae
@public
func Aes192Ctr::xor_bytes(c: &Aes192Ctr, src: Slice$[u8], dst: MutSlice$[u8])
```

将 `src` 与 AES-192-CTR 密钥流异或并写入 `dst`。

### `struct Aes192Gcm`

```ae
@public
struct Aes192Gcm {
    // private fields
}
```

AES-192-GCM 认证加密器（NIST SP 800-38D，24 字节密钥，12 字节 Nonce，16 字节标签）。

#### `Aes192Gcm::KEY_SIZE`

```ae
@public
let Aes192Gcm::KEY_SIZE: usize = 24u;
```

AES-192-GCM 密钥长度（24 字节）。

#### `Aes192Gcm::NONCE_SIZE`

```ae
@public
let Aes192Gcm::NONCE_SIZE: usize = 12u;
```

AES-192-GCM Nonce 长度（12 字节）。

#### `Aes192Gcm::TAG_SIZE`

```ae
@public
let Aes192Gcm::TAG_SIZE: usize = 16u;
```

AES-192-GCM 标签长度（16 字节）。

#### `Aes192Gcm::make`

```ae
@public
func Aes192Gcm::make(key: [24u]u8): Aes192Gcm
```

使用 24 字节密钥构造 AES-192-GCM 认证加密器。

#### `Aes192Gcm::open`

```ae
@public
func Aes192Gcm::open(aead: &readonly Aes192Gcm, nonce: [12u]u8, ad: Slice$[u8], ciphertext_and_tag: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

校验并解密 `ciphertext_and_tag` 到 `dst`。

#### `Aes192Gcm::open_in_place`

```ae
@public
func Aes192Gcm::open_in_place(aead: &readonly Aes192Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8], tag: [16u]u8): Status$[Error]
```

先校验认证标签再原地解密 `buffer`。

#### `Aes192Gcm::seal`

```ae
@public
func Aes192Gcm::seal(aead: &readonly Aes192Gcm, nonce: [12u]u8, ad: Slice$[u8], plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`。

#### `Aes192Gcm::seal_in_place`

```ae
@public
func Aes192Gcm::seal_in_place(aead: &readonly Aes192Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8]): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Aes256`

```ae
@public
struct Aes256 {
    // private fields
}
```

AES-256 常量时间分组密码（FIPS 197，32 字节密钥，16 字节分组，零查找表）。

#### `Aes256::BLOCK_SIZE`

```ae
@public
let Aes256::BLOCK_SIZE: usize = 16u;
```

AES-256 分组长度（16 字节）。

#### `Aes256::KEY_SIZE`

```ae
@public
let Aes256::KEY_SIZE: usize = 32u;
```

AES-256 密钥长度（32 字节）。

#### `Aes256::decrypt_block`

```ae
@public
func Aes256::decrypt_block(c: &readonly Aes256, block: [16u]u8): [16u]u8
```

解密单个 16 字节分组。

#### `Aes256::encrypt_block`

```ae
@public
func Aes256::encrypt_block(c: &readonly Aes256, block: [16u]u8): [16u]u8
```

加密单个 16 字节分组。

#### `Aes256::make`

```ae
@public
func Aes256::make(key: [32u]u8): Aes256
```

使用 32 字节密钥构造 AES-256 分组密码器。

### `struct Aes256Cbc`

```ae
@public
struct Aes256Cbc {
    // private fields
}
```

AES-256-CBC 分组加密模式（NIST SP 800-38A）。

#### `Aes256Cbc::IV_SIZE`

```ae
@public
let Aes256Cbc::IV_SIZE: usize = 16u;
```

AES-256-CBC IV 长度（16 字节）。

#### `Aes256Cbc::KEY_SIZE`

```ae
@public
let Aes256Cbc::KEY_SIZE: usize = 32u;
```

AES-256-CBC 密钥长度（32 字节）。

#### `Aes256Cbc::decrypt_blocks`

```ae
@public
func Aes256Cbc::decrypt_blocks(c: &readonly Aes256Cbc, iv: [16u]u8, data: MutSlice$[u8]): Status$[Error]
```

原地解密整分组对齐的数据（要求 `data.len % 16 == 0`）。

#### `Aes256Cbc::encrypt_blocks`

```ae
@public
func Aes256Cbc::encrypt_blocks(c: &readonly Aes256Cbc, iv: [16u]u8, data: MutSlice$[u8]): Status$[Error]
```

原地加密整分组对齐的数据（要求 `data.len % 16 == 0`）。

#### `Aes256Cbc::make`

```ae
@public
func Aes256Cbc::make(key: [32u]u8): Aes256Cbc
```

使用 32 字节密钥构造 AES-256-CBC 加密器。

### `struct Aes256Cmac`

```ae
@public
struct Aes256Cmac {
    // private fields
}
```

AES-256-CMAC 消息认证码状态（NIST SP 800-38B）。

#### `Aes256Cmac::KEY_SIZE`

```ae
@public
let Aes256Cmac::KEY_SIZE: usize = 32u;
```

AES-256-CMAC 密钥长度（32 字节）。

#### `Aes256Cmac::TAG_SIZE`

```ae
@public
let Aes256Cmac::TAG_SIZE: usize = 16u;
```

AES-256-CMAC 标签长度（16 字节）。

#### `Aes256Cmac::finish`

```ae
@public
func Aes256Cmac::finish(m: &readonly Aes256Cmac): [16u]u8
```

计算 16 字节 AES-256-CMAC 标签（不修改状态）。

#### `Aes256Cmac::mac`

```ae
@public
func Aes256Cmac::mac(key: [32u]u8, data: Slice$[u8]): [16u]u8
```

一次性计算 AES-256-CMAC 标签。

#### `Aes256Cmac::make`

```ae
@public
func Aes256Cmac::make(key: [32u]u8): Aes256Cmac
```

使用 32 字节密钥构造 AES-256-CMAC 认证器。

#### `Aes256Cmac::update`

```ae
@public
func Aes256Cmac::update(m: &Aes256Cmac, data: Slice$[u8])
```

向 AES-256-CMAC 追加消息字节。

#### `Aes256Cmac::verify`

```ae
@public
func Aes256Cmac::verify(key: [32u]u8, data: Slice$[u8], expected_tag: [16u]u8): bool
```

以常量时间验证 AES-256-CMAC 标签。

#### `Aes256Cmac::write`

```ae
@public
func Aes256Cmac::write(m: &Aes256Cmac, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 AES-256-CMAC。

### `struct Aes256Ctr`

```ae
@public
struct Aes256Ctr {
    // private fields
}
```

AES-256-CTR 流密码模式（NIST SP 800-38A）。

#### `Aes256Ctr::IV_SIZE`

```ae
@public
let Aes256Ctr::IV_SIZE: usize = 16u;
```

AES-256-CTR 初始计数器（IV）长度（16 字节）。

#### `Aes256Ctr::KEY_SIZE`

```ae
@public
let Aes256Ctr::KEY_SIZE: usize = 32u;
```

AES-256-CTR 密钥长度（32 字节）。

#### `Aes256Ctr::apply_keystream`

```ae
@public
func Aes256Ctr::apply_keystream(c: &Aes256Ctr, data: MutSlice$[u8])
```

将 AES-256-CTR 密钥流原地异或到 `data`。

#### `Aes256Ctr::make`

```ae
@public
func Aes256Ctr::make(key: [32u]u8, iv: [16u]u8): Aes256Ctr
```

使用 32 字节密钥与 16 字节初始计数器构造 AES-256-CTR 流密码。

#### `Aes256Ctr::xor_bytes`

```ae
@public
func Aes256Ctr::xor_bytes(c: &Aes256Ctr, src: Slice$[u8], dst: MutSlice$[u8])
```

将 `src` 与 AES-256-CTR 密钥流异或并写入 `dst`。

### `struct Aes256Gcm`

```ae
@public
struct Aes256Gcm {
    // private fields
}
```

AES-256-GCM 认证加密器（NIST SP 800-38D，32 字节密钥，12 字节 Nonce，16 字节标签）。

#### `Aes256Gcm::KEY_SIZE`

```ae
@public
let Aes256Gcm::KEY_SIZE: usize = 32u;
```

AES-256-GCM 密钥长度（32 字节）。

#### `Aes256Gcm::NONCE_SIZE`

```ae
@public
let Aes256Gcm::NONCE_SIZE: usize = 12u;
```

AES-256-GCM Nonce 长度（12 字节）。

#### `Aes256Gcm::TAG_SIZE`

```ae
@public
let Aes256Gcm::TAG_SIZE: usize = 16u;
```

AES-256-GCM 标签长度（16 字节）。

#### `Aes256Gcm::make`

```ae
@public
func Aes256Gcm::make(key: [32u]u8): Aes256Gcm
```

使用 32 字节密钥构造 AES-256-GCM 认证加密器。

#### `Aes256Gcm::open`

```ae
@public
func Aes256Gcm::open(aead: &readonly Aes256Gcm, nonce: [12u]u8, ad: Slice$[u8], ciphertext_and_tag: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

校验并解密 `ciphertext_and_tag` 到 `dst`。

#### `Aes256Gcm::open_in_place`

```ae
@public
func Aes256Gcm::open_in_place(aead: &readonly Aes256Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8], tag: [16u]u8): Status$[Error]
```

先校验认证标签再原地解密 `buffer`。

#### `Aes256Gcm::seal`

```ae
@public
func Aes256Gcm::seal(aead: &readonly Aes256Gcm, nonce: [12u]u8, ad: Slice$[u8], plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`。

#### `Aes256Gcm::seal_in_place`

```ae
@public
func Aes256Gcm::seal_in_place(aead: &readonly Aes256Gcm, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8]): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Aes256GcmSiv`

```ae
@public
struct Aes256GcmSiv {
    // private fields
}
```

AES-256-GCM-SIV 抗 Nonce 重用认证加密器（RFC 8452，32 字节密钥，12 字节 Nonce，16 字节标签）。

#### `Aes256GcmSiv::KEY_SIZE`

```ae
@public
let Aes256GcmSiv::KEY_SIZE: usize = 32u;
```

AES-256-GCM-SIV 密钥长度（32 字节）。

#### `Aes256GcmSiv::NONCE_SIZE`

```ae
@public
let Aes256GcmSiv::NONCE_SIZE: usize = 12u;
```

AES-256-GCM-SIV Nonce 长度（12 字节）。

#### `Aes256GcmSiv::TAG_SIZE`

```ae
@public
let Aes256GcmSiv::TAG_SIZE: usize = 16u;
```

AES-256-GCM-SIV 标签长度（16 字节）。

#### `Aes256GcmSiv::make`

```ae
@public
func Aes256GcmSiv::make(key: [32u]u8): Aes256GcmSiv
```

使用 32 字节密钥构造 AES-256-GCM-SIV 认证加密器。

#### `Aes256GcmSiv::open`

```ae
@public
func Aes256GcmSiv::open(aead: &readonly Aes256GcmSiv, nonce: [12u]u8, ad: Slice$[u8], ciphertext_and_tag: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

校验并解密 `ciphertext_and_tag` 到 `dst`。

#### `Aes256GcmSiv::open_in_place`

```ae
@public
func Aes256GcmSiv::open_in_place(
    aead: &readonly Aes256GcmSiv,
    nonce: [12u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8],
    tag: [16u]u8
): Status$[Error]
```

解密并常量时间校验 16 字节认证标签；校验失败时立即清零 `buffer` 并返回 `ERR_AUTH_FAILED`。

#### `Aes256GcmSiv::seal`

```ae
@public
func Aes256GcmSiv::seal(aead: &readonly Aes256GcmSiv, nonce: [12u]u8, ad: Slice$[u8], plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`。

#### `Aes256GcmSiv::seal_in_place`

```ae
@public
func Aes256GcmSiv::seal_in_place(aead: &readonly Aes256GcmSiv, nonce: [12u]u8, ad: Slice$[u8], buffer: MutSlice$[u8]): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Aes256KeyWrap`

```ae
@public
struct Aes256KeyWrap;
```

AES-256 密钥包装算法（RFC 3394）。

#### `Aes256KeyWrap::unwrap`

```ae
@public
func Aes256KeyWrap::unwrap(kek: [32u]u8, ciphertext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

使用 32 字节 KEK 解包并常量时间校验完整性（失败时清零 `dst` 并返回 `ERR_AUTH_FAILED`）。

#### `Aes256KeyWrap::wrap`

```ae
@public
func Aes256KeyWrap::wrap(kek: [32u]u8, plaintext: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

使用 32 字节 KEK 包装密钥明文（要求 `plaintext.len >= 16` 且为 8 字节倍数，`dst.len == plaintext.len + 8`）。

### `struct Argon2`

```ae
@public
struct Argon2;
```

Argon2 内存困难口令密钥派生算法（RFC 9106 v1.3）。

#### `Argon2::derive`

```ae
@public
func Argon2::derive(
    alloc: Allocator,
    password: Slice$[u8],
    salt: Slice$[u8],
    params: Argon2Params,
    dst: MutSlice$[u8]
): Status$[Error]
```

使用 Argon2（RFC 9106 v1.3，支持 Argon2d/Argon2i/Argon2id）派生密钥写入 `dst`（长度须 `>= 4` 字节）。
通过 `alloc` 申请工作内存，并在返回前自动安全清零并释放。

### `enum Argon2Mode`

```ae
@public
enum Argon2Mode: u32 {
    Argon2d = 0_u32,
    Argon2i = 1_u32,
    Argon2id = 2_u32,
}
```

Argon2 算法变体模式（RFC 9106）。

#### Members
- `Argon2d`: 数据相关寻址（抗 GPU 最强，存在缓存侧信道风险，适合离线加密）。
- `Argon2i`: 数据无关寻址（无缓存侧信道，抗权衡攻击略弱）。
- `Argon2id`: 混合模式（前两片采用数据无关，后续采用数据相关，RFC 9106 默认推荐）。

### `struct Argon2Params`

```ae
@public
struct Argon2Params {
    mode: Argon2Mode,
    memory_kib: u32,
    iterations: u32,
    lanes: u32,
    secret: Slice$[u8],
    ad: Slice$[u8],
}
```

Argon2 参数配置（RFC 9106，版本 `0x13`）。

#### Fields
- `mode`: 算法变体（推荐 `Argon2Mode::Argon2id`）。
- `memory_kib`: 内存开销（KiB），须 `>= 8 * lanes`。
- `iterations`: 迭代次数 `t`，须 `>= 1`。
- `lanes`: 并行度（通道数）`p`，须满足 `1 <= lanes <= 0x00FF_FFFF`。
- `secret`: 可选密钥（Pepper），不用时传 `Slice$[u8]::empty()`。
- `ad`: 可选关联数据，不用时传 `Slice$[u8]::empty()`。

### `struct Argon2id`

```ae
@public
struct Argon2id;
```

Argon2id 便捷入口（RFC 9106 默认推荐变体）。

#### `Argon2id::derive`

```ae
@public
func Argon2id::derive(
    alloc: Allocator,
    password: Slice$[u8],
    salt: Slice$[u8],
    memory_kib: u32,
    iterations: u32,
    lanes: u32,
    dst: MutSlice$[u8]
): Status$[Error]
```

便捷调用 Argon2id（RFC 9106 默认推荐模式，无额外密钥与关联数据）。

### `struct Bcrypt`

```ae
@public
struct Bcrypt;
```

Bcrypt 口令哈希算法（OpenBSD `$2b$` / Eksblowfish，零堆分配）。

#### `Bcrypt::HASH_SIZE`

```ae
@public
let Bcrypt::HASH_SIZE: usize = 23u;
```

Bcrypt 原始摘要长度（23 字节）。

#### `Bcrypt::MAX_COST`

```ae
@public
let Bcrypt::MAX_COST: u32 = 31_u32;
```

Bcrypt 最大开销因子（`31`）。

#### `Bcrypt::MCF_SIZE`

```ae
@public
let Bcrypt::MCF_SIZE: usize = 60u;
```

Bcrypt MCF 字符串长度（60 字节，格式 `$2b$CC$<22字节盐><31字节摘要>`）。

#### `Bcrypt::MIN_COST`

```ae
@public
let Bcrypt::MIN_COST: u32 = 4_u32;
```

Bcrypt 最小开销因子（`4`）。

#### `Bcrypt::SALT_SIZE`

```ae
@public
let Bcrypt::SALT_SIZE: usize = 16u;
```

Bcrypt 盐值长度（16 字节）。

#### `Bcrypt::hash_mcf`

```ae
@public
func Bcrypt::hash_mcf(password: Slice$[u8], salt: [16u]u8, cost: u32): Result$[[60u]u8, Error]
```

生成标准 60 字节 `$2b$` MCF 编码 Bcrypt 口令哈希。

#### `Bcrypt::hash_raw`

```ae
@public
func Bcrypt::hash_raw(password: Slice$[u8], salt: [16u]u8, cost: u32): Result$[[23u]u8, Error]
```

计算 Bcrypt 23 字节原始摘要（按 `$2b$` 规范截断至前 72 字节并附加 `\0`；`cost` 须在 `4..=31`）。

#### `Bcrypt::verify_mcf`

```ae
@public
func Bcrypt::verify_mcf(password: Slice$[u8], mcf: String): Result$[bool, Error]
```

常量时间校验口令与 60 字节 Bcrypt MCF 哈希（兼容 `$2a$` / `$2b$` / `$2y$` 前缀）。
若 `mcf` 格式非法返回 `Err`，校验通过返回 `Ok{ true }`，口令不匹配返回 `Ok{ false }`。

### `struct Blake2b`

```ae
@public
struct Blake2b {
    // private fields
}
```

BLAKE2b 流式哈希与密钥 MAC 状态（RFC 7693）。

#### `Blake2b::BLOCK_SIZE`

```ae
@public
let Blake2b::BLOCK_SIZE: usize = 128u;
```

BLAKE2b 分组长度（128 字节）。

#### `Blake2b::DIGEST_SIZE`

```ae
@public
let Blake2b::DIGEST_SIZE: usize = 64u;
```

BLAKE2b 默认与最大摘要长度（64 字节）。

#### `Blake2b::MAX_KEY_SIZE`

```ae
@public
let Blake2b::MAX_KEY_SIZE: usize = 64u;
```

BLAKE2b 最大密钥长度（64 字节）。

#### `Blake2b::finish`

```ae
@public
func Blake2b::finish(s: &readonly Blake2b): [64u]u8
```

计算 64 字节 BLAKE2b 摘要（不修改 `s`；仅适用于 `out_len == 64`）。

#### `Blake2b::finish_into`

```ae
@public
func Blake2b::finish_into(s: &readonly Blake2b, dst: MutSlice$[u8]): Status$[Error]
```

将 BLAKE2b 摘要写入 `dst`（不修改 `s`；要求 `dst.len == out_len`）。

#### `Blake2b::hash`

```ae
@public
func Blake2b::hash(data: Slice$[u8]): [64u]u8
```

一次性计算输入切片的 64 字节 BLAKE2b 摘要。

#### `Blake2b::hash_into`

```ae
@public
func Blake2b::hash_into(data: Slice$[u8], key: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

一次性计算自定义长度（`dst.len` 在 `1..=64` 之间）及可选密钥的 BLAKE2b 摘要。

#### `Blake2b::make`

```ae
@public
func Blake2b::make(): Blake2b
```

构造默认 64 字节无密钥 BLAKE2b 流式哈希器。

#### `Blake2b::make_keyed`

```ae
@public
func Blake2b::make_keyed(key: Slice$[u8]): Result$[Blake2b, Error]
```

构造带密钥的 64 字节 BLAKE2b MAC 状态（密钥长度 `0..=64` 字节）。

#### `Blake2b::make_with_len`

```ae
@public
func Blake2b::make_with_len(out_len: usize, key: Slice$[u8]): Result$[Blake2b, Error]
```

构造自定义输出长度（`1..=64` 字节）和可选密钥（`0..=64` 字节）的 BLAKE2b 状态。

#### `Blake2b::update`

```ae
@public
func Blake2b::update(s: &Blake2b, data: Slice$[u8])
```

向 BLAKE2b 状态追加输入字节。

#### `Blake2b::write`

```ae
@public
func Blake2b::write(s: &Blake2b, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 BLAKE2b 状态。

### `struct Blake2s`

```ae
@public
struct Blake2s {
    // private fields
}
```

BLAKE2s 流式哈希与密钥 MAC 状态（RFC 7693）。

#### `Blake2s::BLOCK_SIZE`

```ae
@public
let Blake2s::BLOCK_SIZE: usize = 64u;
```

BLAKE2s 分组长度（64 字节）。

#### `Blake2s::DIGEST_SIZE`

```ae
@public
let Blake2s::DIGEST_SIZE: usize = 32u;
```

BLAKE2s 默认与最大摘要长度（32 字节）。

#### `Blake2s::MAX_KEY_SIZE`

```ae
@public
let Blake2s::MAX_KEY_SIZE: usize = 32u;
```

BLAKE2s 最大密钥长度（32 字节）。

#### `Blake2s::finish`

```ae
@public
func Blake2s::finish(s: &readonly Blake2s): [32u]u8
```

计算 32 字节 BLAKE2s 摘要（不修改 `s`；仅适用于 `out_len == 32`）。

#### `Blake2s::finish_into`

```ae
@public
func Blake2s::finish_into(s: &readonly Blake2s, dst: MutSlice$[u8]): Status$[Error]
```

将 BLAKE2s 摘要写入 `dst`（不修改 `s`；要求 `dst.len == out_len`）。

#### `Blake2s::hash`

```ae
@public
func Blake2s::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 32 字节 BLAKE2s 摘要。

#### `Blake2s::hash_into`

```ae
@public
func Blake2s::hash_into(data: Slice$[u8], key: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

一次性计算自定义长度（`dst.len` 在 `1..=32` 之间）及可选密钥的 BLAKE2s 摘要。

#### `Blake2s::make`

```ae
@public
func Blake2s::make(): Blake2s
```

构造默认 32 字节无密钥 BLAKE2s 流式哈希器。

#### `Blake2s::make_keyed`

```ae
@public
func Blake2s::make_keyed(key: Slice$[u8]): Result$[Blake2s, Error]
```

构造带密钥的 32 字节 BLAKE2s MAC 状态（密钥长度 `0..=32` 字节）。

#### `Blake2s::make_with_len`

```ae
@public
func Blake2s::make_with_len(out_len: usize, key: Slice$[u8]): Result$[Blake2s, Error]
```

构造自定义输出长度（`1..=32` 字节）和可选密钥（`0..=32` 字节）的 BLAKE2s 状态。

#### `Blake2s::update`

```ae
@public
func Blake2s::update(s: &Blake2s, data: Slice$[u8])
```

向 BLAKE2s 状态追加输入字节。

#### `Blake2s::write`

```ae
@public
func Blake2s::write(s: &Blake2s, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 BLAKE2s 状态。

### `struct Blake3`

```ae
@public
struct Blake3 {
    // private fields
}
```

BLAKE3 流式哈希 / Keyed MAC / KDF 状态。

#### `Blake3::BLOCK_SIZE`

```ae
@public
let Blake3::BLOCK_SIZE: usize = 64u;
```

BLAKE3 内部块长度（64 字节）。

#### `Blake3::DIGEST_SIZE`

```ae
@public
let Blake3::DIGEST_SIZE: usize = 32u;
```

BLAKE3 默认摘要长度（32 字节）。

#### `Blake3::KEY_SIZE`

```ae
@public
let Blake3::KEY_SIZE: usize = 32u;
```

BLAKE3 密钥长度（32 字节）。

#### `Blake3::derive_key`

```ae
@public
func Blake3::derive_key(context: String, key_material: Slice$[u8], dst: MutSlice$[u8])
```

一次性使用 BLAKE3 KDF 模式从上下文 `context` 与密钥材料 `key_material` 派生任意长度密钥写入 `dst`。

#### `Blake3::finish`

```ae
@public
func Blake3::finish(h: &readonly Blake3): [32u]u8
```

计算默认 32 字节 BLAKE3 摘要（不修改 `h` 的内部状态）。

#### `Blake3::finish_xof`

```ae
@public
func Blake3::finish_xof(h: &readonly Blake3): Blake3Output
```

返回可寻址的 BLAKE3 XOF 输出读取器（不修改 `h` 的内部状态）。

#### `Blake3::hash`

```ae
@public
func Blake3::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 32 字节 BLAKE3 摘要。

#### `Blake3::hash_keyed`

```ae
@public
func Blake3::hash_keyed(key: [32u]u8, data: Slice$[u8]): [32u]u8
```

一次性计算 32 字节 BLAKE3 Keyed MAC。

#### `Blake3::make`

```ae
@public
func Blake3::make(): Blake3
```

构造默认无密钥 BLAKE3 流式哈希器。

#### `Blake3::make_derive_key`

```ae
@public
func Blake3::make_derive_key(context: String): Blake3
```

构造 BLAKE3 密钥派生（KDF）模式哈希器；`context` 应为硬编码全局唯一的应用上下文字符串。

#### `Blake3::make_keyed`

```ae
@public
func Blake3::make_keyed(key: [32u]u8): Blake3
```

构造 32 字节密钥的 BLAKE3 Keyed MAC 哈希器。

#### `Blake3::update`

```ae
@public
func Blake3::update(h: &Blake3, data: Slice$[u8])
```

向 BLAKE3 状态追加输入字节。

#### `Blake3::write`

```ae
@public
func Blake3::write(h: &Blake3, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 BLAKE3 状态。

### `struct Blake3Output`

```ae
@public
struct Blake3Output {
    // private fields
}
```

BLAKE3 可寻址可扩展输出（XOF）读取器，由 `Blake3::finish_xof` 返回。

#### `Blake3Output::fill`

```ae
@public
func Blake3Output::fill(o: &Blake3Output, dst: MutSlice$[u8])
```

从当前偏移位置连续生成任意长度 BLAKE3 XOF 输出字节到 `dst`。

#### `Blake3Output::seek`

```ae
@public
func Blake3Output::seek(o: &Blake3Output, byte_offset: u64)
```

设置 BLAKE3 XOF 输出流的当前字节偏移位置。

### `struct ChaCha12Rng`

```ae
@public
struct ChaCha12Rng {
    // private fields
}
```

基于 ChaCha12 的高速密码学安全伪随机数生成器（12 轮，32 字节种子，对接 `core::Random`）。

#### `ChaCha12Rng::SEED_SIZE`

```ae
@public
let ChaCha12Rng::SEED_SIZE: usize = 32u;
```

ChaCha12Rng 种子长度（32 字节）。

#### `ChaCha12Rng::as_random`

```ae
@public
func ChaCha12Rng::as_random(r: &ChaCha12Rng): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `ChaCha12Rng::fill`

```ae
@public
func ChaCha12Rng::fill(r: &ChaCha12Rng, dst: MutSlice$[u8])
```

填充密码学随机字节到 `dst`（实现 `core::Random` 契约）。

#### `ChaCha12Rng::make`

```ae
@public
func ChaCha12Rng::make(seed: [32u]u8): ChaCha12Rng
```

使用 32 字节高熵种子构造 ChaCha12Rng。

#### `ChaCha12Rng::make_with_stream`

```ae
@public
func ChaCha12Rng::make_with_stream(seed: [32u]u8, stream: u64): ChaCha12Rng
```

使用 32 字节种子与 64 位流 ID 构造 ChaCha12Rng。

#### `ChaCha12Rng::next_u32`

```ae
@public
func ChaCha12Rng::next_u32(r: &ChaCha12Rng): u32
```

生成下一个随机 `u32`。

#### `ChaCha12Rng::next_u64`

```ae
@public
func ChaCha12Rng::next_u64(r: &ChaCha12Rng): u64
```

生成下一个随机 `u64`。

### `struct ChaCha20`

```ae
@public
struct ChaCha20 {
    // private fields
}
```

ChaCha20 流密码状态（RFC 8439，32 字节密钥，12 字节 Nonce，32 位块计数器）。

#### `ChaCha20::BLOCK_SIZE`

```ae
@public
let ChaCha20::BLOCK_SIZE: usize = 64u;
```

ChaCha20 分组长度（64 字节）。

#### `ChaCha20::KEY_SIZE`

```ae
@public
let ChaCha20::KEY_SIZE: usize = 32u;
```

ChaCha20 密钥长度（32 字节）。

#### `ChaCha20::NONCE_SIZE`

```ae
@public
let ChaCha20::NONCE_SIZE: usize = 12u;
```

ChaCha20 Nonce 长度（12 字节）。

#### `ChaCha20::apply_keystream`

```ae
@public
func ChaCha20::apply_keystream(c: &ChaCha20, data: MutSlice$[u8])
```

将 ChaCha20 密钥流原地异或到 `data`（加密与解密相同）。

#### `ChaCha20::make`

```ae
@public
func ChaCha20::make(key: [32u]u8, nonce: [12u]u8, counter: u32): ChaCha20
```

构造 ChaCha20 流密码（`counter` 为初始 32 位块计数器，RFC 8439 默认常用 `0` 或 `1`）。

#### `ChaCha20::seek`

```ae
@public
func ChaCha20::seek(c: &ChaCha20, block_counter: u32)
```

将 ChaCha20 块计数器重置到指定位置（丢弃当前块剩余密钥流）。

#### `ChaCha20::xor_bytes`

```ae
@public
func ChaCha20::xor_bytes(c: &ChaCha20, src: Slice$[u8], dst: MutSlice$[u8])
```

将 `src` 与 ChaCha20 密钥流异或并写入 `dst`；要求 `dst.len == src.len`，否则触发 `trap`。

### `struct ChaCha20Poly1305`

```ae
@public
struct ChaCha20Poly1305 {
    // private fields
}
```

ChaCha20-Poly1305 认证加密器（RFC 8439，32 字节密钥，12 字节 Nonce，16 字节标签）。

#### `ChaCha20Poly1305::KEY_SIZE`

```ae
@public
let ChaCha20Poly1305::KEY_SIZE: usize = 32u;
```

ChaCha20-Poly1305 密钥长度（32 字节）。

#### `ChaCha20Poly1305::NONCE_SIZE`

```ae
@public
let ChaCha20Poly1305::NONCE_SIZE: usize = 12u;
```

ChaCha20-Poly1305 Nonce 长度（12 字节）。

#### `ChaCha20Poly1305::TAG_SIZE`

```ae
@public
let ChaCha20Poly1305::TAG_SIZE: usize = 16u;
```

ChaCha20-Poly1305 认证标签长度（16 字节）。

#### `ChaCha20Poly1305::make`

```ae
@public
func ChaCha20Poly1305::make(key: [32u]u8): ChaCha20Poly1305
```

使用 32 字节密钥构造 ChaCha20-Poly1305 认证加密器。

#### `ChaCha20Poly1305::open`

```ae
@public
func ChaCha20Poly1305::open(
    aead: &readonly ChaCha20Poly1305,
    nonce: [12u]u8,
    ad: Slice$[u8],
    ciphertext_and_tag: Slice$[u8],
    dst: MutSlice$[u8]
): Status$[Error]
```

校验并解密 `ciphertext_and_tag`（`密文 || 16字节标签`）到 `dst`（要求 `dst.len == ciphertext_and_tag.len - 16`）。

#### `ChaCha20Poly1305::open_in_place`

```ae
@public
func ChaCha20Poly1305::open_in_place(
    aead: &readonly ChaCha20Poly1305,
    nonce: [12u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8],
    tag: [16u]u8
): Status$[Error]
```

先以常量时间校验 16 字节认证标签，通过后再原地解密 `buffer`。
校验失败时返回 `ERR_AUTH_FAILED` 且不修改 `buffer`。

#### `ChaCha20Poly1305::seal`

```ae
@public
func ChaCha20Poly1305::seal(
    aead: &readonly ChaCha20Poly1305,
    nonce: [12u]u8,
    ad: Slice$[u8],
    plaintext: Slice$[u8],
    dst: MutSlice$[u8]
): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`（要求 `dst.len == plaintext.len + 16`）。

#### `ChaCha20Poly1305::seal_in_place`

```ae
@public
func ChaCha20Poly1305::seal_in_place(
    aead: &readonly ChaCha20Poly1305,
    nonce: [12u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8]
): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签（不消耗加密器状态）。

### `struct ChaCha20Rng`

```ae
@public
struct ChaCha20Rng {
    // private fields
}
```

基于 ChaCha20 的密码学安全伪随机数生成器（CSPRNG，32 字节种子，对接 `core::Random`）。

#### `ChaCha20Rng::SEED_SIZE`

```ae
@public
let ChaCha20Rng::SEED_SIZE: usize = 32u;
```

ChaCha20Rng 种子长度（32 字节）。

#### `ChaCha20Rng::as_random`

```ae
@public
func ChaCha20Rng::as_random(r: &ChaCha20Rng): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `ChaCha20Rng::fill`

```ae
@public
func ChaCha20Rng::fill(r: &ChaCha20Rng, dst: MutSlice$[u8])
```

填充密码学随机字节到 `dst`（实现 `core::Random` 契约）。

#### `ChaCha20Rng::make`

```ae
@public
func ChaCha20Rng::make(seed: [32u]u8): ChaCha20Rng
```

使用 32 字节高熵种子构造 ChaCha20Rng（生产环境请从 `os::random_bytes` 获取种子）。

#### `ChaCha20Rng::make_with_stream`

```ae
@public
func ChaCha20Rng::make_with_stream(seed: [32u]u8, stream: u64): ChaCha20Rng
```

使用 32 字节种子与 64 位独立流 ID 构造 ChaCha20Rng。

#### `ChaCha20Rng::next_u32`

```ae
@public
func ChaCha20Rng::next_u32(r: &ChaCha20Rng): u32
```

生成下一个随机 `u32`。

#### `ChaCha20Rng::next_u64`

```ae
@public
func ChaCha20Rng::next_u64(r: &ChaCha20Rng): u64
```

生成下一个随机 `u64`。

### `struct ChaCha8Rng`

```ae
@public
struct ChaCha8Rng {
    // private fields
}
```

基于 ChaCha8 的超高速密码学伪随机数生成器（8 轮，32 字节种子，对接 `core::Random`）。

#### `ChaCha8Rng::SEED_SIZE`

```ae
@public
let ChaCha8Rng::SEED_SIZE: usize = 32u;
```

ChaCha8Rng 种子长度（32 字节）。

#### `ChaCha8Rng::as_random`

```ae
@public
func ChaCha8Rng::as_random(r: &ChaCha8Rng): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `ChaCha8Rng::fill`

```ae
@public
func ChaCha8Rng::fill(r: &ChaCha8Rng, dst: MutSlice$[u8])
```

填充随机字节到 `dst`（实现 `core::Random` 契约）。

#### `ChaCha8Rng::make`

```ae
@public
func ChaCha8Rng::make(seed: [32u]u8): ChaCha8Rng
```

使用 32 字节种子构造 ChaCha8Rng。

#### `ChaCha8Rng::make_with_stream`

```ae
@public
func ChaCha8Rng::make_with_stream(seed: [32u]u8, stream: u64): ChaCha8Rng
```

使用 32 字节种子与 64 位流 ID 构造 ChaCha8Rng。

#### `ChaCha8Rng::next_u32`

```ae
@public
func ChaCha8Rng::next_u32(r: &ChaCha8Rng): u32
```

生成下一个随机 `u32`。

#### `ChaCha8Rng::next_u64`

```ae
@public
func ChaCha8Rng::next_u64(r: &ChaCha8Rng): u64
```

生成下一个随机 `u64`。

### `struct Crc32`

```ae
@public
struct Crc32 {
    // private fields
}
```

CRC-32（IEEE 802.3 / zlib / PNG / gzip）流式校验和状态（非密码学）。

#### `Crc32::finish`

```ae
@public
func Crc32::finish(h: &readonly Crc32): u32
```

返回当前 CRC-32 校验值（不修改状态）。

#### `Crc32::hash`

```ae
@public
func Crc32::hash(data: Slice$[u8]): u32
```

一次性计算输入切片的 CRC-32（IEEE）校验值。

#### `Crc32::make`

```ae
@public
func Crc32::make(): Crc32
```

构造初始 CRC-32 校验器。

#### `Crc32::reset`

```ae
@public
func Crc32::reset(h: &Crc32)
```

重置 CRC-32 状态。

#### `Crc32::update`

```ae
@public
func Crc32::update(h: &Crc32, data: Slice$[u8])
```

向 CRC-32 追加字节数据。

#### `Crc32::write`

```ae
@public
func Crc32::write(h: &Crc32, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 CRC-32 校验器。

### `struct Crc32c`

```ae
@public
struct Crc32c {
    // private fields
}
```

CRC-32C（Castagnoli / iSCSI / HTTP3 / RocksDB / ext4）流式校验和状态（非密码学）。

#### `Crc32c::finish`

```ae
@public
func Crc32c::finish(h: &readonly Crc32c): u32
```

返回当前 CRC-32C 校验值（不修改状态）。

#### `Crc32c::hash`

```ae
@public
func Crc32c::hash(data: Slice$[u8]): u32
```

一次性计算输入切片的 CRC-32C（Castagnoli）校验值。

#### `Crc32c::make`

```ae
@public
func Crc32c::make(): Crc32c
```

构造初始 CRC-32C 校验器。

#### `Crc32c::reset`

```ae
@public
func Crc32c::reset(h: &Crc32c)
```

重置 CRC-32C 状态。

#### `Crc32c::update`

```ae
@public
func Crc32c::update(h: &Crc32c, data: Slice$[u8])
```

向 CRC-32C 追加字节数据。

#### `Crc32c::write`

```ae
@public
func Crc32c::write(h: &Crc32c, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 CRC-32C 校验器。

### `struct Crc64`

```ae
@public
struct Crc64 {
    // private fields
}
```

CRC-64/XZ（ECMA-182 反射多项式 `0xC96C5795D7870F42`，与 Go `crc64.ECMA` / xz 一致）流式校验器（非密码学）。

#### `Crc64::finish`

```ae
@public
func Crc64::finish(h: &readonly Crc64): u64
```

返回当前 CRC-64 校验值（不修改状态）。

#### `Crc64::hash`

```ae
@public
func Crc64::hash(data: Slice$[u8]): u64
```

一次性计算输入切片的 CRC-64（ECMA/XZ）校验值。

#### `Crc64::make`

```ae
@public
func Crc64::make(): Crc64
```

构造初始 CRC-64（ECMA/XZ）校验器。

#### `Crc64::reset`

```ae
@public
func Crc64::reset(h: &Crc64)
```

重置 CRC-64 状态。

#### `Crc64::update`

```ae
@public
func Crc64::update(h: &Crc64, data: Slice$[u8])
```

向 CRC-64 追加字节数据。

#### `Crc64::write`

```ae
@public
func Crc64::write(h: &Crc64, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 CRC-64 校验器。

### `struct Crc64Iso`

```ae
@public
struct Crc64Iso {
    // private fields
}
```

CRC-64/ISO（ISO-3309 反射多项式 `0xD800000000000000`，与 Go `crc64.ISO` 一致）流式校验器（非密码学）。

#### `Crc64Iso::finish`

```ae
@public
func Crc64Iso::finish(h: &readonly Crc64Iso): u64
```

返回当前 CRC-64/ISO 校验值（不修改状态）。

#### `Crc64Iso::hash`

```ae
@public
func Crc64Iso::hash(data: Slice$[u8]): u64
```

一次性计算输入切片的 CRC-64/ISO 校验值。

#### `Crc64Iso::make`

```ae
@public
func Crc64Iso::make(): Crc64Iso
```

构造初始 CRC-64/ISO 校验器。

#### `Crc64Iso::reset`

```ae
@public
func Crc64Iso::reset(h: &Crc64Iso)
```

重置 CRC-64/ISO 状态。

#### `Crc64Iso::update`

```ae
@public
func Crc64Iso::update(h: &Crc64Iso, data: Slice$[u8])
```

向 CRC-64/ISO 追加字节数据。

#### `Crc64Iso::write`

```ae
@public
func Crc64Iso::write(h: &Crc64Iso, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 CRC-64/ISO 校验器。

### `struct Ed25519`

```ae
@public
struct Ed25519;
```

Ed25519 椭圆曲线数字签名算法（RFC 8032）。

#### `Ed25519::PUBLIC_KEY_SIZE`

```ae
@public
let Ed25519::PUBLIC_KEY_SIZE: usize = 32u;
```

Ed25519 公钥长度（32 字节）。

#### `Ed25519::SEED_SIZE`

```ae
@public
let Ed25519::SEED_SIZE: usize = 32u;
```

Ed25519 私钥种子长度（32 字节）。

#### `Ed25519::SIGNATURE_SIZE`

```ae
@public
let Ed25519::SIGNATURE_SIZE: usize = 64u;
```

Ed25519 签名长度（64 字节）。

#### `Ed25519::keypair_of_seed`

```ae
@public
func Ed25519::keypair_of_seed(seed: [32u]u8): Ed25519Keypair
```

从 32 字节高熵种子构造 Ed25519 密钥对。

#### `Ed25519::public_of_seed`

```ae
@public
func Ed25519::public_of_seed(seed: [32u]u8): [32u]u8
```

从 32 字节私钥种子派生对应的 Ed25519 压缩公钥。

#### `Ed25519::sign`

```ae
@public
func Ed25519::sign(kp: &readonly Ed25519Keypair, message: Slice$[u8]): [64u]u8
```

使用 Ed25519 密钥对为消息 `message` 生成确定性 64 字节签名（RFC 8032 §5.1.6，常量时间）。

#### `Ed25519::verify`

```ae
@public
func Ed25519::verify(public_key: [32u]u8, message: Slice$[u8], signature: [64u]u8): Status$[Error]
```

严格按 RFC 8032 校验 Ed25519 签名（拒绝非规范 `S >= L`、非规范公钥与非法点编码）。
校验通过返回 `Ok`，签名无效返回 `ERR_INVALID_SIGNATURE`，公钥非法返回 `ERR_INVALID_PUBLIC_KEY`。

### `struct Ed25519Keypair`

```ae
@public
struct Ed25519Keypair {
    seed: [32u]u8,
    public: [32u]u8,
}
```

Ed25519 密钥对（32 字节种子与 32 字节公钥）。

#### Fields
- `seed`: 32 字节私钥种子（RFC 8032 私有密钥；释放前请调用 `secure_zero`）。
- `public`: 对应的 32 字节 Ed25519 压缩公钥。

### `struct Fnv1a32`

```ae
@public
struct Fnv1a32 {
    // private fields
}
```

FNV-1a 32 位流式非密码学哈希器。

#### `Fnv1a32::finish`

```ae
@public
func Fnv1a32::finish(h: &readonly Fnv1a32): u32
```

返回当前 FNV-1a 32 位哈希值（不修改状态）。

#### `Fnv1a32::hash`

```ae
@public
func Fnv1a32::hash(data: Slice$[u8]): u32
```

一次性计算输入切片的 FNV-1a 32 位哈希值。

#### `Fnv1a32::make`

```ae
@public
func Fnv1a32::make(): Fnv1a32
```

构造初始 FNV-1a 32 位哈希器。

#### `Fnv1a32::reset`

```ae
@public
func Fnv1a32::reset(h: &Fnv1a32)
```

重置 FNV-1a 32 位哈希器状态。

#### `Fnv1a32::update`

```ae
@public
func Fnv1a32::update(h: &Fnv1a32, data: Slice$[u8])
```

向 FNV-1a 32 位哈希器追加字节数据。

#### `Fnv1a32::write`

```ae
@public
func Fnv1a32::write(h: &Fnv1a32, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 FNV-1a 32 位哈希器。

### `struct Fnv1a64`

```ae
@public
struct Fnv1a64 {
    // private fields
}
```

FNV-1a 64 位流式非密码学哈希器。

#### `Fnv1a64::finish`

```ae
@public
func Fnv1a64::finish(h: &readonly Fnv1a64): u64
```

返回当前 FNV-1a 64 位哈希值（不修改状态）。

#### `Fnv1a64::hash`

```ae
@public
func Fnv1a64::hash(data: Slice$[u8]): u64
```

一次性计算输入切片的 FNV-1a 64 位哈希值。

#### `Fnv1a64::make`

```ae
@public
func Fnv1a64::make(): Fnv1a64
```

构造初始 FNV-1a 64 位哈希器。

#### `Fnv1a64::reset`

```ae
@public
func Fnv1a64::reset(h: &Fnv1a64)
```

重置 FNV-1a 64 位哈希器状态。

#### `Fnv1a64::update`

```ae
@public
func Fnv1a64::update(h: &Fnv1a64, data: Slice$[u8])
```

向 FNV-1a 64 位哈希器追加字节数据。

#### `Fnv1a64::write`

```ae
@public
func Fnv1a64::write(h: &Fnv1a64, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 FNV-1a 64 位哈希器。

### `struct HkdfSha256`

```ae
@public
struct HkdfSha256;
```

HKDF-SHA256 密钥派生算法（RFC 5869）。

#### `HkdfSha256::MAX_OUTPUT_SIZE`

```ae
@public
let HkdfSha256::MAX_OUTPUT_SIZE: usize = 8160u;
```

HKDF-SHA256 单次 `expand` 最大输出长度（255 × 32 = 8160 字节）。

#### `HkdfSha256::PRK_SIZE`

```ae
@public
let HkdfSha256::PRK_SIZE: usize = 32u;
```

HKDF-SHA256 伪随机密钥（PRK）长度（32 字节）。

#### `HkdfSha256::derive`

```ae
@public
func HkdfSha256::derive(salt: Slice$[u8], ikm: Slice$[u8], info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

一次性执行 HKDF-SHA256 Extract + Expand，派生输出写入 `dst`。

#### `HkdfSha256::expand`

```ae
@public
func HkdfSha256::expand(prk: [32u]u8, info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

HKDF-SHA256 Expand 阶段：将 32 字节 `prk` 与上下文 `info` 扩展至 `dst`（最长 8160 字节）。

#### `HkdfSha256::extract`

```ae
@public
func HkdfSha256::extract(salt: Slice$[u8], ikm: Slice$[u8]): [32u]u8
```

HKDF-SHA256 Extract 阶段：从可选盐值 `salt` 与输入密钥材料 `ikm` 提取 32 字节 PRK。

### `struct HkdfSha384`

```ae
@public
struct HkdfSha384;
```

HKDF-SHA384 密钥派生算法（RFC 5869）。

#### `HkdfSha384::MAX_OUTPUT_SIZE`

```ae
@public
let HkdfSha384::MAX_OUTPUT_SIZE: usize = 12240u;
```

HKDF-SHA384 单次 `expand` 最大输出长度（255 × 48 = 12240 字节）。

#### `HkdfSha384::PRK_SIZE`

```ae
@public
let HkdfSha384::PRK_SIZE: usize = 48u;
```

HKDF-SHA384 伪随机密钥（PRK）长度（48 字节）。

#### `HkdfSha384::derive`

```ae
@public
func HkdfSha384::derive(salt: Slice$[u8], ikm: Slice$[u8], info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

一次性执行 HKDF-SHA384 Extract + Expand，派生输出写入 `dst`。

#### `HkdfSha384::expand`

```ae
@public
func HkdfSha384::expand(prk: [48u]u8, info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

HKDF-SHA384 Expand 阶段：将 48 字节 `prk` 与上下文 `info` 扩展至 `dst`（最长 12240 字节）。

#### `HkdfSha384::extract`

```ae
@public
func HkdfSha384::extract(salt: Slice$[u8], ikm: Slice$[u8]): [48u]u8
```

HKDF-SHA384 Extract 阶段：从可选盐值 `salt` 与输入密钥材料 `ikm` 提取 48 字节 PRK。

### `struct HkdfSha512`

```ae
@public
struct HkdfSha512;
```

HKDF-SHA512 密钥派生算法（RFC 5869）。

#### `HkdfSha512::MAX_OUTPUT_SIZE`

```ae
@public
let HkdfSha512::MAX_OUTPUT_SIZE: usize = 16320u;
```

HKDF-SHA512 单次 `expand` 最大输出长度（255 × 64 = 16320 字节）。

#### `HkdfSha512::PRK_SIZE`

```ae
@public
let HkdfSha512::PRK_SIZE: usize = 64u;
```

HKDF-SHA512 伪随机密钥（PRK）长度（64 字节）。

#### `HkdfSha512::derive`

```ae
@public
func HkdfSha512::derive(salt: Slice$[u8], ikm: Slice$[u8], info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

一次性执行 HKDF-SHA512 Extract + Expand，派生输出写入 `dst`。

#### `HkdfSha512::expand`

```ae
@public
func HkdfSha512::expand(prk: [64u]u8, info: Slice$[u8], dst: MutSlice$[u8]): Status$[Error]
```

HKDF-SHA512 Expand 阶段：将 64 字节 `prk` 与上下文 `info` 扩展至 `dst`（最长 16320 字节）。

#### `HkdfSha512::extract`

```ae
@public
func HkdfSha512::extract(salt: Slice$[u8], ikm: Slice$[u8]): [64u]u8
```

HKDF-SHA512 Extract 阶段：从可选盐值 `salt` 与输入密钥材料 `ikm` 提取 64 字节 PRK。

### `struct HmacSha1`

```ae
@public
struct HmacSha1 {
    // private fields
}
```

HMAC-SHA1 消息认证码状态（RFC 2104，常用于 TOTP/HOTP 与旧协议兼容）。

#### `HmacSha1::TAG_SIZE`

```ae
@public
let HmacSha1::TAG_SIZE: usize = 20u;
```

HMAC-SHA1 标签长度（20 字节）。

#### `HmacSha1::finish`

```ae
@public
func HmacSha1::finish(m: &readonly HmacSha1): [20u]u8
```

计算 20 字节 HMAC-SHA1 认证标签（不修改 `m`）。

#### `HmacSha1::mac`

```ae
@public
func HmacSha1::mac(key: Slice$[u8], data: Slice$[u8]): [20u]u8
```

一次性计算 HMAC-SHA1 标签。

#### `HmacSha1::make`

```ae
@public
func HmacSha1::make(key: Slice$[u8]): HmacSha1
```

使用密钥 `key` 构造 HMAC-SHA1 流式认证器。

#### `HmacSha1::update`

```ae
@public
func HmacSha1::update(m: &HmacSha1, data: Slice$[u8])
```

向 HMAC-SHA1 追加消息字节。

#### `HmacSha1::verify`

```ae
@public
func HmacSha1::verify(key: Slice$[u8], data: Slice$[u8], expected_tag: [20u]u8): bool
```

以常量时间验证 `expected_tag` 是否与 `HmacSha1::mac(key, data)` 一致。

#### `HmacSha1::write`

```ae
@public
func HmacSha1::write(m: &HmacSha1, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 HMAC-SHA1。

### `struct HmacSha256`

```ae
@public
struct HmacSha256 {
    // private fields
}
```

HMAC-SHA256 消息认证码状态（RFC 2104 / RFC 4231）。

#### `HmacSha256::TAG_SIZE`

```ae
@public
let HmacSha256::TAG_SIZE: usize = 32u;
```

HMAC-SHA256 标签长度（32 字节）。

#### `HmacSha256::finish`

```ae
@public
func HmacSha256::finish(m: &readonly HmacSha256): [32u]u8
```

计算 32 字节 HMAC-SHA256 认证标签（不修改 `m`）。

#### `HmacSha256::mac`

```ae
@public
func HmacSha256::mac(key: Slice$[u8], data: Slice$[u8]): [32u]u8
```

一次性计算 HMAC-SHA256 标签。

#### `HmacSha256::make`

```ae
@public
func HmacSha256::make(key: Slice$[u8]): HmacSha256
```

使用密钥 `key` 构造 HMAC-SHA256 流式认证器。

#### `HmacSha256::update`

```ae
@public
func HmacSha256::update(m: &HmacSha256, data: Slice$[u8])
```

向 HMAC-SHA256 追加消息字节。

#### `HmacSha256::verify`

```ae
@public
func HmacSha256::verify(key: Slice$[u8], data: Slice$[u8], expected_tag: [32u]u8): bool
```

以常量时间验证 `expected_tag` 是否与 `HmacSha256::mac(key, data)` 一致。

#### `HmacSha256::write`

```ae
@public
func HmacSha256::write(m: &HmacSha256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 HMAC-SHA256。

### `struct HmacSha384`

```ae
@public
struct HmacSha384 {
    // private fields
}
```

HMAC-SHA384 消息认证码状态（RFC 2104 / RFC 4231）。

#### `HmacSha384::TAG_SIZE`

```ae
@public
let HmacSha384::TAG_SIZE: usize = 48u;
```

HMAC-SHA384 标签长度（48 字节）。

#### `HmacSha384::finish`

```ae
@public
func HmacSha384::finish(m: &readonly HmacSha384): [48u]u8
```

计算 48 字节 HMAC-SHA384 认证标签（不修改 `m`）。

#### `HmacSha384::mac`

```ae
@public
func HmacSha384::mac(key: Slice$[u8], data: Slice$[u8]): [48u]u8
```

一次性计算 HMAC-SHA384 标签。

#### `HmacSha384::make`

```ae
@public
func HmacSha384::make(key: Slice$[u8]): HmacSha384
```

使用密钥 `key` 构造 HMAC-SHA384 流式认证器。

#### `HmacSha384::update`

```ae
@public
func HmacSha384::update(m: &HmacSha384, data: Slice$[u8])
```

向 HMAC-SHA384 追加消息字节。

#### `HmacSha384::verify`

```ae
@public
func HmacSha384::verify(key: Slice$[u8], data: Slice$[u8], expected_tag: [48u]u8): bool
```

以常量时间验证 `expected_tag` 是否与 `HmacSha384::mac(key, data)` 一致。

#### `HmacSha384::write`

```ae
@public
func HmacSha384::write(m: &HmacSha384, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 HMAC-SHA384。

### `struct HmacSha512`

```ae
@public
struct HmacSha512 {
    // private fields
}
```

HMAC-SHA512 消息认证码状态（RFC 2104 / RFC 4231）。

#### `HmacSha512::TAG_SIZE`

```ae
@public
let HmacSha512::TAG_SIZE: usize = 64u;
```

HMAC-SHA512 标签长度（64 字节）。

#### `HmacSha512::finish`

```ae
@public
func HmacSha512::finish(m: &readonly HmacSha512): [64u]u8
```

计算 64 字节 HMAC-SHA512 认证标签（不修改 `m`）。

#### `HmacSha512::mac`

```ae
@public
func HmacSha512::mac(key: Slice$[u8], data: Slice$[u8]): [64u]u8
```

一次性计算 HMAC-SHA512 标签。

#### `HmacSha512::make`

```ae
@public
func HmacSha512::make(key: Slice$[u8]): HmacSha512
```

使用密钥 `key` 构造 HMAC-SHA512 流式认证器。

#### `HmacSha512::update`

```ae
@public
func HmacSha512::update(m: &HmacSha512, data: Slice$[u8])
```

向 HMAC-SHA512 追加消息字节。

#### `HmacSha512::verify`

```ae
@public
func HmacSha512::verify(key: Slice$[u8], data: Slice$[u8], expected_tag: [64u]u8): bool
```

以常量时间验证 `expected_tag` 是否与 `HmacSha512::mac(key, data)` 一致。

#### `HmacSha512::write`

```ae
@public
func HmacSha512::write(m: &HmacSha512, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 HMAC-SHA512。

### `struct Keccak256`

```ae
@public
struct Keccak256 {
    // private fields
}
```

原始 Keccak-256 流式哈希状态（使用填充字节 `0x01`，兼容以太坊等协议）。

#### `Keccak256::BLOCK_SIZE`

```ae
@public
let Keccak256::BLOCK_SIZE: usize = 136u;
```

Keccak-256 速率分组长度（136 字节）。

#### `Keccak256::DIGEST_SIZE`

```ae
@public
let Keccak256::DIGEST_SIZE: usize = 32u;
```

Keccak-256 摘要长度（32 字节）。

#### `Keccak256::finish`

```ae
@public
func Keccak256::finish(h: &readonly Keccak256): [32u]u8
```

计算当前 Keccak-256 摘要（不修改 `h` 的内部状态）。

#### `Keccak256::hash`

```ae
@public
func Keccak256::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 Keccak-256 摘要。

#### `Keccak256::make`

```ae
@public
func Keccak256::make(): Keccak256
```

构造初始 Keccak-256 流式哈希器。

#### `Keccak256::reset`

```ae
@public
func Keccak256::reset(h: &Keccak256)
```

重置 Keccak-256 状态。

#### `Keccak256::update`

```ae
@public
func Keccak256::update(h: &Keccak256, data: Slice$[u8])
```

向 Keccak-256 状态追加输入字节。

#### `Keccak256::write`

```ae
@public
func Keccak256::write(h: &Keccak256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 Keccak-256 哈希状态。

### `struct Md5`

```ae
@public
struct Md5 {
    // private fields
}
```

MD5 流式哈希状态（RFC 1321）。

> 警告：MD5 已被密码学攻破，仅用于兼容旧协议或非安全校验，切勿用于签名、口令或完整性保护。

#### `Md5::BLOCK_SIZE`

```ae
@public
let Md5::BLOCK_SIZE: usize = 64u;
```

MD5 分组长度（64 字节）。

#### `Md5::DIGEST_SIZE`

```ae
@public
let Md5::DIGEST_SIZE: usize = 16u;
```

MD5 摘要长度（16 字节）。

#### `Md5::finish`

```ae
@public
func Md5::finish(h: &readonly Md5): [16u]u8
```

计算当前 MD5 摘要（不修改 `h` 的内部状态，可继续追加输入）。

#### `Md5::hash`

```ae
@public
func Md5::hash(data: Slice$[u8]): [16u]u8
```

一次性计算输入切片的 MD5 摘要。

#### `Md5::make`

```ae
@public
func Md5::make(): Md5
```

构造初始 MD5 流式哈希器。

#### `Md5::reset`

```ae
@public
func Md5::reset(h: &Md5)
```

将 MD5 状态重置为初始值。

#### `Md5::update`

```ae
@public
func Md5::update(h: &Md5, data: Slice$[u8])
```

向 MD5 状态追加输入字节。

#### `Md5::write`

```ae
@public
func Md5::write(h: &Md5, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 MD5 哈希状态并返回写入字节数。

### `struct MlKem1024`

```ae
@public
struct MlKem1024;
```

后量子密钥封装算法 ML-KEM-1024（NIST FIPS 203，原 Kyber-1024）。

#### `MlKem1024::CT_SIZE`

```ae
@public
let MlKem1024::CT_SIZE: usize = 1568u;
```

ML-KEM-1024 密文长度（1568 字节）。

#### `MlKem1024::DK_SIZE`

```ae
@public
let MlKem1024::DK_SIZE: usize = 3168u;
```

ML-KEM-1024 解封装私钥长度（3168 字节）。

#### `MlKem1024::EK_SIZE`

```ae
@public
let MlKem1024::EK_SIZE: usize = 1568u;
```

ML-KEM-1024 封装公钥长度（1568 字节）。

#### `MlKem1024::SEED_SIZE`

```ae
@public
let MlKem1024::SEED_SIZE: usize = 64u;
```

ML-KEM-1024 确定性密钥派生种子长度（64 字节，`d || z`）。

#### `MlKem1024::SHARED_SIZE`

```ae
@public
let MlKem1024::SHARED_SIZE: usize = 32u;
```

ML-KEM-1024 共享密钥长度（32 字节）。

#### `MlKem1024::decapsulate`

```ae
@public
func MlKem1024::decapsulate(
    dk: &readonly [3168u]u8,
    ciphertext: &readonly [1568u]u8
): Result$[[32u]u8, Error]
```

使用解封装私钥 `dk` 解封装密文 `ciphertext`（FIPS 203 `ML-KEM.Decaps`，密文篡改时恒定时间隐式拒绝）。

#### `MlKem1024::encapsulate`

```ae
@public
func MlKem1024::encapsulate(ek: &readonly [1568u]u8, rng: &Random): Result$[MlKem1024Encaps, Error]
```

使用 `rng` 对封装公钥 `ek` 执行封装（FIPS 203 `ML-KEM.Encaps`），返回密文与 32 字节共享密钥。

#### `MlKem1024::encapsulate_deterministic`

```ae
@public
func MlKem1024::encapsulate_deterministic(
    ek: &readonly [1568u]u8,
    randomness: [32u]u8
): Result$[MlKem1024Encaps, Error]
```

使用显式 32 字节随机源 `randomness` 对封装公钥 `ek` 执行确定性封装（FIPS 203 `ML-KEM.Encaps_internal`）。

#### `MlKem1024::generate_keypair`

```ae
@public
func MlKem1024::generate_keypair(rng: &Random): MlKem1024Keypair
```

使用 `rng` 生成 ML-KEM-1024 密钥对（FIPS 203 `ML-KEM.KeyGen`）。

#### `MlKem1024::keypair_of_seed`

```ae
@public
func MlKem1024::keypair_of_seed(seed: [64u]u8): MlKem1024Keypair
```

从 64 字节种子 `d || z` 确定性派生 ML-KEM-1024 密钥对（FIPS 203 `ML-KEM.KeyGen_internal`）。

### `struct MlKem1024Encaps`

```ae
@public
struct MlKem1024Encaps {
    ciphertext: [1568u]u8,
    shared_secret: [32u]u8,
}
```

ML-KEM-1024 封装结果（密文与 32 字节共享密钥）。

#### Fields
- `ciphertext`: 1568 字节密文。
- `shared_secret`: 32 字节共享密钥。

### `struct MlKem1024Keypair`

```ae
@public
struct MlKem1024Keypair {
    ek: [1568u]u8,
    dk: [3168u]u8,
}
```

ML-KEM-1024 密钥对（NIST FIPS 203，安全等级 5）。

#### Fields
- `ek`: 1568 字节封装公钥（Encapsulation Key）。
- `dk`: 3168 字节解封装私钥（Decapsulation Key，销毁前请调用 `secure_zero`）。

### `struct MlKem512`

```ae
@public
struct MlKem512;
```

后量子密钥封装算法 ML-KEM-512（NIST FIPS 203，原 Kyber-512）。

#### `MlKem512::CT_SIZE`

```ae
@public
let MlKem512::CT_SIZE: usize = 768u;
```

ML-KEM-512 密文长度（768 字节）。

#### `MlKem512::DK_SIZE`

```ae
@public
let MlKem512::DK_SIZE: usize = 1632u;
```

ML-KEM-512 解封装私钥长度（1632 字节）。

#### `MlKem512::EK_SIZE`

```ae
@public
let MlKem512::EK_SIZE: usize = 800u;
```

ML-KEM-512 封装公钥长度（800 字节）。

#### `MlKem512::SEED_SIZE`

```ae
@public
let MlKem512::SEED_SIZE: usize = 64u;
```

ML-KEM-512 确定性密钥派生种子长度（64 字节，`d || z`）。

#### `MlKem512::SHARED_SIZE`

```ae
@public
let MlKem512::SHARED_SIZE: usize = 32u;
```

ML-KEM-512 共享密钥长度（32 字节）。

#### `MlKem512::decapsulate`

```ae
@public
func MlKem512::decapsulate(
    dk: &readonly [1632u]u8,
    ciphertext: &readonly [768u]u8
): Result$[[32u]u8, Error]
```

使用解封装私钥 `dk` 解封装密文 `ciphertext`（FIPS 203 `ML-KEM.Decaps`，密文篡改时恒定时间隐式拒绝）。

若 `dk` 未通过 FIPS 203 §7.3 完整性校验则返回 `ERR_INVALID_PARAM`。

#### `MlKem512::encapsulate`

```ae
@public
func MlKem512::encapsulate(ek: &readonly [800u]u8, rng: &Random): Result$[MlKem512Encaps, Error]
```

使用 `rng` 对封装公钥 `ek` 执行封装（FIPS 203 `ML-KEM.Encaps`），返回密文与 32 字节共享密钥。

#### `MlKem512::encapsulate_deterministic`

```ae
@public
func MlKem512::encapsulate_deterministic(
    ek: &readonly [800u]u8,
    randomness: [32u]u8
): Result$[MlKem512Encaps, Error]
```

使用显式 32 字节随机源 `randomness` 对封装公钥 `ek` 执行确定性封装（FIPS 203 `ML-KEM.Encaps_internal`）。

若 `ek` 未通过 FIPS 203 §7.2 模数校验则返回 `ERR_INVALID_PUBLIC_KEY`。

#### `MlKem512::generate_keypair`

```ae
@public
func MlKem512::generate_keypair(rng: &Random): MlKem512Keypair
```

使用 `rng` 生成 ML-KEM-512 密钥对（FIPS 203 `ML-KEM.KeyGen`）。

#### `MlKem512::keypair_of_seed`

```ae
@public
func MlKem512::keypair_of_seed(seed: [64u]u8): MlKem512Keypair
```

从 64 字节种子 `d || z` 确定性派生 ML-KEM-512 密钥对（FIPS 203 `ML-KEM.KeyGen_internal`）。

### `struct MlKem512Encaps`

```ae
@public
struct MlKem512Encaps {
    ciphertext: [768u]u8,
    shared_secret: [32u]u8,
}
```

ML-KEM-512 封装结果（密文与 32 字节共享密钥）。

#### Fields
- `ciphertext`: 768 字节密文。
- `shared_secret`: 32 字节共享密钥。

### `struct MlKem512Keypair`

```ae
@public
struct MlKem512Keypair {
    ek: [800u]u8,
    dk: [1632u]u8,
}
```

ML-KEM-512 密钥对（NIST FIPS 203，安全等级 1）。

#### Fields
- `ek`: 800 字节封装公钥（Encapsulation Key）。
- `dk`: 1632 字节解封装私钥（Decapsulation Key，销毁前请调用 `secure_zero`）。

### `struct MlKem768`

```ae
@public
struct MlKem768;
```

后量子密钥封装算法 ML-KEM-768（NIST FIPS 203，原 Kyber-768）。

#### `MlKem768::CT_SIZE`

```ae
@public
let MlKem768::CT_SIZE: usize = 1088u;
```

ML-KEM-768 密文长度（1088 字节）。

#### `MlKem768::DK_SIZE`

```ae
@public
let MlKem768::DK_SIZE: usize = 2400u;
```

ML-KEM-768 解封装私钥长度（2400 字节）。

#### `MlKem768::EK_SIZE`

```ae
@public
let MlKem768::EK_SIZE: usize = 1184u;
```

ML-KEM-768 封装公钥长度（1184 字节）。

#### `MlKem768::SEED_SIZE`

```ae
@public
let MlKem768::SEED_SIZE: usize = 64u;
```

ML-KEM-768 确定性密钥派生种子长度（64 字节，`d || z`）。

#### `MlKem768::SHARED_SIZE`

```ae
@public
let MlKem768::SHARED_SIZE: usize = 32u;
```

ML-KEM-768 共享密钥长度（32 字节）。

#### `MlKem768::decapsulate`

```ae
@public
func MlKem768::decapsulate(
    dk: &readonly [2400u]u8,
    ciphertext: &readonly [1088u]u8
): Result$[[32u]u8, Error]
```

使用解封装私钥 `dk` 解封装密文 `ciphertext`（FIPS 203 `ML-KEM.Decaps`，密文篡改时恒定时间隐式拒绝）。

#### `MlKem768::encapsulate`

```ae
@public
func MlKem768::encapsulate(ek: &readonly [1184u]u8, rng: &Random): Result$[MlKem768Encaps, Error]
```

使用 `rng` 对封装公钥 `ek` 执行封装（FIPS 203 `ML-KEM.Encaps`），返回密文与 32 字节共享密钥。

#### `MlKem768::encapsulate_deterministic`

```ae
@public
func MlKem768::encapsulate_deterministic(
    ek: &readonly [1184u]u8,
    randomness: [32u]u8
): Result$[MlKem768Encaps, Error]
```

使用显式 32 字节随机源 `randomness` 对封装公钥 `ek` 执行确定性封装（FIPS 203 `ML-KEM.Encaps_internal`）。

#### `MlKem768::generate_keypair`

```ae
@public
func MlKem768::generate_keypair(rng: &Random): MlKem768Keypair
```

使用 `rng` 生成 ML-KEM-768 密钥对（FIPS 203 `ML-KEM.KeyGen`）。

#### `MlKem768::keypair_of_seed`

```ae
@public
func MlKem768::keypair_of_seed(seed: [64u]u8): MlKem768Keypair
```

从 64 字节种子 `d || z` 确定性派生 ML-KEM-768 密钥对（FIPS 203 `ML-KEM.KeyGen_internal`）。

### `struct MlKem768Encaps`

```ae
@public
struct MlKem768Encaps {
    ciphertext: [1088u]u8,
    shared_secret: [32u]u8,
}
```

ML-KEM-768 封装结果（密文与 32 字节共享密钥）。

#### Fields
- `ciphertext`: 1088 字节密文。
- `shared_secret`: 32 字节共享密钥。

### `struct MlKem768Keypair`

```ae
@public
struct MlKem768Keypair {
    ek: [1184u]u8,
    dk: [2400u]u8,
}
```

ML-KEM-768 密钥对（NIST FIPS 203，安全等级 3，现代 TLS 1.3 默认推荐）。

#### Fields
- `ek`: 1184 字节封装公钥（Encapsulation Key）。
- `dk`: 2400 字节解封装私钥（Decapsulation Key，销毁前请调用 `secure_zero`）。

### `struct P256`

```ae
@public
struct P256;
```

NIST P-256（`secp256r1`）椭圆曲线 ECDH 与 ECDSA 算法（FIPS 186-5 / RFC 6979）。

#### `P256::PUBLIC_COMPRESSED_SIZE`

```ae
@public
let P256::PUBLIC_COMPRESSED_SIZE: usize = 33u;
```

P-256 压缩 SEC 1 公钥长度（33 字节，`0x02`/`0x03 || x`）。

#### `P256::PUBLIC_UNCOMPRESSED_SIZE`

```ae
@public
let P256::PUBLIC_UNCOMPRESSED_SIZE: usize = 65u;
```

P-256 未压缩 SEC 1 公钥长度（65 字节，`0x04 || x || y`）。

#### `P256::SECRET_SIZE`

```ae
@public
let P256::SECRET_SIZE: usize = 32u;
```

P-256 私钥标量长度（32 字节）。

#### `P256::SHARED_SIZE`

```ae
@public
let P256::SHARED_SIZE: usize = 32u;
```

P-256 ECDH 共享密钥长度（32 字节，共享点 `x` 坐标大端编码）。

#### `P256::SIGNATURE_SIZE`

```ae
@public
let P256::SIGNATURE_SIZE: usize = 64u;
```

P-256 ECDSA 固定宽度签名长度（64 字节，IEEE P1363 `r || s` 大端编码）。

#### `P256::compress_public`

```ae
@public
func P256::compress_public(public_key: Slice$[u8]): Result$[[33u]u8, Error]
```

校验并转换 P-256 公钥（兼容 33 字节压缩与 65 字节未压缩格式）为 33 字节压缩 SEC 1 编码。

#### `P256::decompress_public`

```ae
@public
func P256::decompress_public(public_key: Slice$[u8]): Result$[[65u]u8, Error]
```

校验并转换 P-256 公钥（兼容 33 字节压缩与 65 字节未压缩格式）为 65 字节未压缩 SEC 1 编码。

#### `P256::diffie_hellman`

```ae
@public
func P256::diffie_hellman(secret: [32u]u8, peer_public: Slice$[u8]): Result$[[32u]u8, Error]
```

执行 P-256 ECDH 密钥交换（自动校验私钥与对端曲线点，兼容压缩/未压缩 SEC 1 公钥），返回 32 字节共享 `x` 坐标。

#### `P256::generate_keypair`

```ae
@public
func P256::generate_keypair(rng: &Random): P256Keypair
```

使用 `rng` 拒绝采样生成一对合法的 P-256 密钥对（生产环境请使用密码学安全随机源）。

#### `P256::keypair_of_secret`

```ae
@public
func P256::keypair_of_secret(secret: [32u]u8): Result$[P256Keypair, Error]
```

从 32 字节私钥构造 P-256 密钥对；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `P256::public_compressed_of_secret`

```ae
@public
func P256::public_compressed_of_secret(secret: [32u]u8): Result$[[33u]u8, Error]
```

从 32 字节大端私钥派生 33 字节压缩 SEC 1 公钥；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `P256::public_of_secret`

```ae
@public
func P256::public_of_secret(secret: [32u]u8): Result$[[65u]u8, Error]
```

从 32 字节大端私钥派生 65 字节未压缩 SEC 1 公钥；私钥为 0 或 `>= n` 时返回 `ERR_INVALID_PARAM`。

#### `P256::sign`

```ae
@public
func P256::sign(secret: [32u]u8, message: Slice$[u8]): Result$[[64u]u8, Error]
```

使用 SHA-256 与 RFC 6979 确定性 Nonce 对 `message` 生成 64 字节 P-256 ECDSA 签名（`r || s`）。

#### `P256::sign_prehashed`

```ae
@public
func P256::sign_prehashed(secret: [32u]u8, digest: [32u]u8): Result$[[64u]u8, Error]
```

使用 RFC 6979 确定性 Nonce 对预哈希 32 字节摘要 `digest` 生成 64 字节 P-256 ECDSA 签名（`r || s`）。

#### `P256::sign_with_random`

```ae
@public
func P256::sign_with_random(secret: [32u]u8, message: Slice$[u8], rng: &Random): Result$[[64u]u8, Error]
```

使用 SHA-256 与 RFC 6979 §3.6 混合随机熵（Hedged Nonce）对 `message` 生成 P-256 ECDSA 签名。

#### `P256::verify`

```ae
@public
func P256::verify(public_key: Slice$[u8], message: Slice$[u8], signature: [64u]u8): Status$[Error]
```

使用 SHA-256 校验 `message` 的 P-256 ECDSA 签名（公钥兼容 33/65 字节 SEC 1 格式）。

#### `P256::verify_prehashed`

```ae
@public
func P256::verify_prehashed(public_key: Slice$[u8], digest: [32u]u8, signature: [64u]u8): Status$[Error]
```

校验预哈希 32 字节摘要 `digest` 的 P-256 ECDSA 签名（公钥兼容 33/65 字节 SEC 1 格式）。

### `struct P256Keypair`

```ae
@public
struct P256Keypair {
    secret: [32u]u8,
    public: [65u]u8,
}
```

NIST P-256（`secp256r1`）密钥对（32 字节私钥与 65 字节未压缩 SEC 1 公钥）。

#### Fields
- `secret`: 32 字节大端私钥标量（满足 `1 <= d < n`，销毁前请调用 `secure_zero`）。
- `public`: 65 字节未压缩 SEC 1 公钥（`0x04 || x || y`）。

### `struct P384`

```ae
@public
struct P384;
```

NIST P-384（`secp384r1`）椭圆曲线 ECDH 与 ECDSA 算法（FIPS 186-5 / RFC 6979）。

#### `P384::PUBLIC_COMPRESSED_SIZE`

```ae
@public
let P384::PUBLIC_COMPRESSED_SIZE: usize = 49u;
```

P-384 压缩 SEC 1 公钥长度（49 字节，`0x02`/`0x03 || x`）。

#### `P384::PUBLIC_UNCOMPRESSED_SIZE`

```ae
@public
let P384::PUBLIC_UNCOMPRESSED_SIZE: usize = 97u;
```

P-384 未压缩 SEC 1 公钥长度（97 字节，`0x04 || x || y`）。

#### `P384::SECRET_SIZE`

```ae
@public
let P384::SECRET_SIZE: usize = 48u;
```

P-384 私钥标量长度（48 字节）。

#### `P384::SHARED_SIZE`

```ae
@public
let P384::SHARED_SIZE: usize = 48u;
```

P-384 ECDH 共享密钥长度（48 字节，共享点 `x` 坐标大端编码）。

#### `P384::SIGNATURE_SIZE`

```ae
@public
let P384::SIGNATURE_SIZE: usize = 96u;
```

P-384 ECDSA 固定宽度签名长度（96 字节，IEEE P1363 `r || s` 大端编码）。

#### `P384::compress_public`

```ae
@public
func P384::compress_public(public_key: Slice$[u8]): Result$[[49u]u8, Error]
```

校验并转换 P-384 公钥（兼容 49/97 字节 SEC 1 格式）为 49 字节压缩 SEC 1 编码。

#### `P384::decompress_public`

```ae
@public
func P384::decompress_public(public_key: Slice$[u8]): Result$[[97u]u8, Error]
```

校验并转换 P-384 公钥（兼容 49/97 字节 SEC 1 格式）为 97 字节未压缩 SEC 1 编码。

#### `P384::diffie_hellman`

```ae
@public
func P384::diffie_hellman(secret: [48u]u8, peer_public: Slice$[u8]): Result$[[48u]u8, Error]
```

执行 P-384 ECDH 密钥交换（自动校验私钥与对端曲线点，兼容 49/97 字节公钥），返回 48 字节共享 `x` 坐标。

#### `P384::generate_keypair`

```ae
@public
func P384::generate_keypair(rng: &Random): P384Keypair
```

使用 `rng` 拒绝采样生成一对合法的 P-384 密钥对。

#### `P384::keypair_of_secret`

```ae
@public
func P384::keypair_of_secret(secret: [48u]u8): Result$[P384Keypair, Error]
```

从 48 字节私钥构造 P-384 密钥对；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `P384::public_compressed_of_secret`

```ae
@public
func P384::public_compressed_of_secret(secret: [48u]u8): Result$[[49u]u8, Error]
```

从 48 字节大端私钥派生 49 字节压缩 SEC 1 公钥；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `P384::public_of_secret`

```ae
@public
func P384::public_of_secret(secret: [48u]u8): Result$[[97u]u8, Error]
```

从 48 字节大端私钥派生 97 字节未压缩 SEC 1 公钥；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `P384::sign`

```ae
@public
func P384::sign(secret: [48u]u8, message: Slice$[u8]): Result$[[96u]u8, Error]
```

使用 SHA-384 与 RFC 6979 确定性 Nonce 对 `message` 生成 96 字节 P-384 ECDSA 签名（`r || s`）。

#### `P384::sign_prehashed`

```ae
@public
func P384::sign_prehashed(secret: [48u]u8, digest: [48u]u8): Result$[[96u]u8, Error]
```

使用 RFC 6979 确定性 Nonce 对预哈希 48 字节摘要 `digest` 生成 96 字节 P-384 ECDSA 签名（`r || s`）。

#### `P384::sign_with_random`

```ae
@public
func P384::sign_with_random(secret: [48u]u8, message: Slice$[u8], rng: &Random): Result$[[96u]u8, Error]
```

使用 SHA-384 与 RFC 6979 §3.6 混合随机熵（Hedged Nonce）对 `message` 生成 P-384 ECDSA 签名。

#### `P384::verify`

```ae
@public
func P384::verify(public_key: Slice$[u8], message: Slice$[u8], signature: [96u]u8): Status$[Error]
```

使用 SHA-384 校验 `message` 的 P-384 ECDSA 签名（公钥兼容 49/97 字节 SEC 1 格式）。

#### `P384::verify_prehashed`

```ae
@public
func P384::verify_prehashed(public_key: Slice$[u8], digest: [48u]u8, signature: [96u]u8): Status$[Error]
```

校验预哈希 48 字节摘要 `digest` 的 P-384 ECDSA 签名（公钥兼容 49/97 字节 SEC 1 格式）。

### `struct P384Keypair`

```ae
@public
struct P384Keypair {
    secret: [48u]u8,
    public: [97u]u8,
}
```

NIST P-384（`secp384r1`）密钥对（48 字节私钥与 97 字节未压缩 SEC 1 公钥）。

#### Fields
- `secret`: 48 字节大端私钥标量（满足 `1 <= d < n`，销毁前请调用 `secure_zero`）。
- `public`: 97 字节未压缩 SEC 1 公钥（`0x04 || x || y`）。

### `struct Pbkdf2Sha1`

```ae
@public
struct Pbkdf2Sha1;
```

PBKDF2-HMAC-SHA1 密钥派生算法（RFC 2898 / RFC 6070，主要用于兼容 WPA2 / 旧协议）。

#### `Pbkdf2Sha1::derive`

```ae
@public
func Pbkdf2Sha1::derive(
    password: Slice$[u8],
    salt: Slice$[u8],
    iterations: u32,
    dst: MutSlice$[u8]
): Status$[Error]
```

使用 PBKDF2-HMAC-SHA1 从 `password`、`salt` 与迭代次数 `iterations`（须 `>= 1`）派生密钥写入 `dst`。

### `struct Pbkdf2Sha256`

```ae
@public
struct Pbkdf2Sha256;
```

PBKDF2-HMAC-SHA256 密钥派生算法（RFC 8018）。

#### `Pbkdf2Sha256::derive`

```ae
@public
func Pbkdf2Sha256::derive(
    password: Slice$[u8],
    salt: Slice$[u8],
    iterations: u32,
    dst: MutSlice$[u8]
): Status$[Error]
```

使用 PBKDF2-HMAC-SHA256 从 `password`、`salt` 与迭代次数 `iterations`（须 `>= 1`）派生密钥写入 `dst`。

### `struct Pbkdf2Sha512`

```ae
@public
struct Pbkdf2Sha512;
```

PBKDF2-HMAC-SHA512 密钥派生算法（RFC 8018）。

#### `Pbkdf2Sha512::derive`

```ae
@public
func Pbkdf2Sha512::derive(
    password: Slice$[u8],
    salt: Slice$[u8],
    iterations: u32,
    dst: MutSlice$[u8]
): Status$[Error]
```

使用 PBKDF2-HMAC-SHA512 从 `password`、`salt` 与迭代次数 `iterations`（须 `>= 1`）派生密钥写入 `dst`。

### `struct Pcg32`

```ae
@public
struct Pcg32 {
    // private fields
}
```

PCG32（PCG-XSH-RR 64/32）非密码学伪随机数生成器（支持多流 ID，对接 `core::Random`）。

#### `Pcg32::as_random`

```ae
@public
func Pcg32::as_random(r: &Pcg32): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `Pcg32::fill`

```ae
@public
func Pcg32::fill(r: &Pcg32, dst: MutSlice$[u8])
```

填充伪随机字节到 `dst`（实现 `core::Random` 契约）。

#### `Pcg32::make`

```ae
@public
func Pcg32::make(seed: u64, stream: u64): Pcg32
```

使用种子 `seed` 与流序号 `stream` 构造 PCG32（遵循官方 O'Neill 播种步骤）。

#### `Pcg32::next_u32`

```ae
@public
func Pcg32::next_u32(r: &Pcg32): u32
```

生成下一个 32 位伪随机整数。

### `struct Pcg64`

```ae
@public
struct Pcg64 {
    // private fields
}
```

PCG64（PCG-XSL-RR 128/64）非密码学伪随机数生成器（基于 `u64::mul_hi` 硬件 128 位 LCG，对接 `core::Random`）。

#### `Pcg64::as_random`

```ae
@public
func Pcg64::as_random(r: &Pcg64): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `Pcg64::fill`

```ae
@public
func Pcg64::fill(r: &Pcg64, dst: MutSlice$[u8])
```

填充伪随机字节到 `dst`（实现 `core::Random` 契约）。

#### `Pcg64::make`

```ae
@public
func Pcg64::make(seed: u64): Pcg64
```

使用 64 位种子构造默认流 PCG64。

#### `Pcg64::make_with_stream`

```ae
@public
func Pcg64::make_with_stream(seed_hi: u64, seed_lo: u64, stream_hi: u64, stream_lo: u64): Pcg64
```

使用 128 位种子 `(seed_hi, seed_lo)` 与 128 位流序号 `(stream_hi, stream_lo)` 构造 PCG64。

#### `Pcg64::next_u64`

```ae
@public
func Pcg64::next_u64(r: &Pcg64): u64
```

生成下一个 64 位伪随机整数（PCG-XSL-RR 输出变换）。

### `struct Poly1305`

```ae
@public
struct Poly1305 {
    // private fields
}
```

Poly1305 一次性消息认证码状态（RFC 8439）。

> 安全提示：每个 32 字节密钥必须严格仅使用一次（通常由 ChaCha20/XChaCha20 为每条消息派生）。

#### `Poly1305::KEY_SIZE`

```ae
@public
let Poly1305::KEY_SIZE: usize = 32u;
```

Poly1305 密钥长度（32 字节）。

#### `Poly1305::TAG_SIZE`

```ae
@public
let Poly1305::TAG_SIZE: usize = 16u;
```

Poly1305 标签长度（16 字节）。

#### `Poly1305::finish`

```ae
@public
func Poly1305::finish(p: &readonly Poly1305): [16u]u8
```

计算 16 字节 Poly1305 认证标签（不修改 `p` 的内部状态）。

#### `Poly1305::mac`

```ae
@public
func Poly1305::mac(key: [32u]u8, data: Slice$[u8]): [16u]u8
```

一次性计算 Poly1305 认证标签。

#### `Poly1305::make`

```ae
@public
func Poly1305::make(key: [32u]u8): Poly1305
```

使用 32 字节一次性密钥构造 Poly1305 状态。

#### `Poly1305::update`

```ae
@public
func Poly1305::update(p: &Poly1305, data: Slice$[u8])
```

向 Poly1305 追加消息字节。

#### `Poly1305::verify`

```ae
@public
func Poly1305::verify(key: [32u]u8, data: Slice$[u8], expected_tag: [16u]u8): bool
```

以常量时间验证 `expected_tag` 是否与 `Poly1305::mac(key, data)` 一致。

#### `Poly1305::write`

```ae
@public
func Poly1305::write(p: &Poly1305, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 Poly1305 状态。

### `struct Rsa`

```ae
@public
struct Rsa;
```

RSA 签名、验签、加密与解密算法命名空间（RFC 8017）。

#### `Rsa::DEFAULT_EXPONENT`

```ae
@public
let Rsa::DEFAULT_EXPONENT: u64 = 65537_u64;
```

RSA 默认公钥指数（`65537`）。

#### `Rsa::MAX_MODULUS_BYTES`

```ae
@public
let Rsa::MAX_MODULUS_BYTES: usize = 512u;
```

RSA 最大支持的模数字节长度（512 字节 = 4096 位）。

#### `Rsa::decrypt_oaep`

```ae
@public
func Rsa::decrypt_oaep(
    priv: &readonly RsaPrivateKey,
    hash: RsaHash,
    label: Slice$[u8],
    ciphertext: Slice$[u8],
    pt_out: MutSlice$[u8]
): Result$[usize, Error]
```

执行 RSAES-OAEP 私钥解密（RFC 8017 §7.1.2，常量时间解填充校验防 Manger 侧信道攻击），返回明文字节数。

#### `Rsa::decrypt_pkcs1v15`

```ae
@public
func Rsa::decrypt_pkcs1v15(
    priv: &readonly RsaPrivateKey,
    ciphertext: Slice$[u8],
    pt_out: MutSlice$[u8]
): Result$[usize, Error]
```

执行 RSAES-PKCS1-v1_5 私钥解密（RFC 8017 §7.2.2，常量时间填充校验），返回明文字节数。

> 安全提示：仅用于兼容历史协议，新系统请优先使用 `Rsa::decrypt_oaep`。

#### `Rsa::encrypt_oaep`

```ae
@public
func Rsa::encrypt_oaep(
    pub_key: &readonly RsaPublicKey,
    hash: RsaHash,
    label: Slice$[u8],
    plaintext: Slice$[u8],
    rng: &Random,
    ct_out: MutSlice$[u8]
): Result$[usize, Error]
```

使用 `rng` 执行 RSAES-OAEP 公钥加密（RFC 8017 §7.1.1，推荐默认加密方案），返回密文字节数。

#### `Rsa::encrypt_oaep_with_seed`

```ae
@public
func Rsa::encrypt_oaep_with_seed(
    pub_key: &readonly RsaPublicKey,
    hash: RsaHash,
    label: Slice$[u8],
    plaintext: Slice$[u8],
    seed: Slice$[u8],
    ct_out: MutSlice$[u8]
): Result$[usize, Error]
```

使用显式种子 `seed`（长度须等于哈希摘要长度）执行确定性 RSAES-OAEP 加密（RFC 8017 §7.1.1）。

#### `Rsa::encrypt_pkcs1v15`

```ae
@public
func Rsa::encrypt_pkcs1v15(
    pub_key: &readonly RsaPublicKey,
    plaintext: Slice$[u8],
    rng: &Random,
    ct_out: MutSlice$[u8]
): Result$[usize, Error]
```

使用 `rng` 执行 RSAES-PKCS1-v1_5 公钥加密（RFC 8017 §7.2.1）。

> 安全提示：PKCS#1 v1.5 加密存在 Bleichenbacher 填充预言机风险，仅用于兼容历史协议；新系统请优先使用 `Rsa::encrypt_oaep`。

#### `Rsa::sign_pkcs1v15`

```ae
@public
func Rsa::sign_pkcs1v15(
    priv: &readonly RsaPrivateKey,
    hash: RsaHash,
    message: Slice$[u8],
    sig_out: MutSlice$[u8]
): Result$[usize, Error]
```

生成 RSASSA-PKCS1-v1_5 签名（RFC 8017 §8.2.1）写入 `sig_out`（需 `>= modulus_len`），返回签名长度。

#### `Rsa::sign_pss`

```ae
@public
func Rsa::sign_pss(
    priv: &readonly RsaPrivateKey,
    hash: RsaHash,
    message: Slice$[u8],
    rng: &Random,
    sig_out: MutSlice$[u8]
): Result$[usize, Error]
```

使用 `rng` 生成与哈希等长随机盐值的 RSASSA-PSS 签名（RFC 8017 §8.1.1，推荐默认签名方案）。

#### `Rsa::sign_pss_with_salt`

```ae
@public
func Rsa::sign_pss_with_salt(
    priv: &readonly RsaPrivateKey,
    hash: RsaHash,
    message: Slice$[u8],
    salt: Slice$[u8],
    sig_out: MutSlice$[u8]
): Result$[usize, Error]
```

使用显式盐值 `salt` 生成确定性 RSASSA-PSS 签名（RFC 8017 §8.1.1，适用于确定性向量测试或自定义盐长）。

#### `Rsa::verify_pkcs1v15`

```ae
@public
func Rsa::verify_pkcs1v15(
    pub_key: &readonly RsaPublicKey,
    hash: RsaHash,
    message: Slice$[u8],
    signature: Slice$[u8]
): Status$[Error]
```

校验 RSASSA-PKCS1-v1_5 签名（RFC 8017 §8.2.2）。

#### `Rsa::verify_pss`

```ae
@public
func Rsa::verify_pss(
    pub_key: &readonly RsaPublicKey,
    hash: RsaHash,
    message: Slice$[u8],
    signature: Slice$[u8],
    salt_len: usize
): Status$[Error]
```

校验 RSASSA-PSS 签名（RFC 8017 §8.1.2），要求盐值长度严格等于 `salt_len`（标准为对应哈希摘要长度）。

### `enum RsaHash`

```ae
@public
enum RsaHash: u8 {
    Sha256 = 0_u8,
    Sha384 = 1_u8,
    Sha512 = 2_u8,
}
```

RSA 签名与 OAEP 加密所用的底层密码学哈希算法。

#### Members
- `Sha256`: SHA-256（32 字节摘要，默认推荐）。
- `Sha384`: SHA-384（48 字节摘要）。
- `Sha512`: SHA-512（64 字节摘要）。

### `struct RsaPrivateKey`

```ae
@public
struct RsaPrivateKey {
    // private fields
}
```

RSA 私钥（最高支持 4096 位模数，支持 CRT 加速与 Bellcore 故障注入校验；销毁前请调用 `secure_zero`）。

#### `RsaPrivateKey::generate`

```ae
@public
func RsaPrivateKey::generate(rng: &Random, bits: usize): Result$[RsaPrivateKey, Error]
```

使用 `rng` 生成指定位宽的 RSA 密钥对（`bits` 支持 `1024`、`2048`、`3072`、`4096`，固定 `e = 65537`）。

> 生产环境建议使用 `bits = 2048` 或以上，并传入密码学安全随机源。

#### `RsaPrivateKey::make_from_components`

```ae
@public
func RsaPrivateKey::make_from_components(n_be: Slice$[u8], e: u64, d_be: Slice$[u8]): Result$[RsaPrivateKey, Error]
```

从原始分量 `(n_be, e, d_be)` 构造 RSA 私钥（无 CRT 加速，直接执行常量时间模幂）。

#### `RsaPrivateKey::make_from_primes`

```ae
@public
func RsaPrivateKey::make_from_primes(p_be: Slice$[u8], q_be: Slice$[u8], e: u64): Result$[RsaPrivateKey, Error]
```

从一对大素数 `p_be`、`q_be`（大端编码）与公钥指数 `e` 构造带 CRT 加速的 RSA 私钥。

#### `RsaPrivateKey::modulus_bits`

```ae
@public
func RsaPrivateKey::modulus_bits(priv: &readonly RsaPrivateKey): usize
```

返回 RSA 私钥模数的位长度。

#### `RsaPrivateKey::modulus_len`

```ae
@public
func RsaPrivateKey::modulus_len(priv: &readonly RsaPrivateKey): usize
```

返回 RSA 私钥模数的字节长度 `k`。

#### `RsaPrivateKey::public_key`

```ae
@public
func RsaPrivateKey::public_key(priv: &readonly RsaPrivateKey): RsaPublicKey
```

提取 RSA 私钥对应的公钥副本。

### `struct RsaPublicKey`

```ae
@public
struct RsaPublicKey {
    // private fields
}
```

RSA 公钥（最高支持 4096 位模数，栈上值类型，零堆分配）。

#### `RsaPublicKey::exponent`

```ae
@public
func RsaPublicKey::exponent(pub_key: &readonly RsaPublicKey): u64
```

返回 RSA 公钥指数 `e`。

#### `RsaPublicKey::make`

```ae
@public
func RsaPublicKey::make(n_be: Slice$[u8], e: u64): Result$[RsaPublicKey, Error]
```

从大端模数 `n_be`（512..=4096 位奇数）与公钥指数 `e`（`>= 3` 奇数）构造 RSA 公钥。

> 安全提示：生产环境建议使用至少 2048 位模数与 `e = 65537`。

#### `RsaPublicKey::modulus_bits`

```ae
@public
func RsaPublicKey::modulus_bits(pub_key: &readonly RsaPublicKey): usize
```

返回 RSA 公钥模数的位长度（如 `2048`）。

#### `RsaPublicKey::modulus_len`

```ae
@public
func RsaPublicKey::modulus_len(pub_key: &readonly RsaPublicKey): usize
```

返回 RSA 公钥模数的字节长度 `k`（如 RSA-2048 返回 `256`）。

#### `RsaPublicKey::to_modulus_bytes`

```ae
@public
func RsaPublicKey::to_modulus_bytes(pub_key: &readonly RsaPublicKey, dst: MutSlice$[u8]): Result$[usize, Error]
```

将 RSA 公钥模数按大端编码写入 `dst`（要求 `dst.len >= modulus_len`），返回写入字节数。

### `struct Scrypt`

```ae
@public
struct Scrypt;
```

Scrypt 内存困难口令密钥派生算法（RFC 7914）。

#### `Scrypt::derive`

```ae
@public
func Scrypt::derive(
    alloc: Allocator,
    password: Slice$[u8],
    salt: Slice$[u8],
    params: ScryptParams,
    dst: MutSlice$[u8]
): Status$[Error]
```

使用 Scrypt（RFC 7914）从口令 `password` 与盐值 `salt` 派生密钥写入 `dst`。
通过 `alloc` 申请工作内存，并在返回前自动安全清零并释放全部临时缓冲区。

### `struct ScryptParams`

```ae
@public
struct ScryptParams {
    log_n: u8,
    r: u32,
    p: u32,
}
```

Scrypt 参数配置（RFC 7914）。

#### Fields
- `log_n`: CPU/内存开销指数，`N = 2^log_n`（须满足 `1 <= log_n <= 30`）。
- `r`: 分组大小因子（通常为 `8`，须 `>= 1`）。
- `p`: 并行度因子（通常为 `1`，须 `>= 1` 且 `r * p < 2^30`）。

### `struct Secp256k1`

```ae
@public
struct Secp256k1;
```

`secp256k1` 椭圆曲线 ECDH、ECDSA（RFC 6979 + BIP-62 低 S 规范化）与 BIP-340 Schnorr 签名算法。

#### `Secp256k1::PUBLIC_COMPRESSED_SIZE`

```ae
@public
let Secp256k1::PUBLIC_COMPRESSED_SIZE: usize = 33u;
```

`secp256k1` 压缩 SEC 1 公钥长度（33 字节）。

#### `Secp256k1::PUBLIC_UNCOMPRESSED_SIZE`

```ae
@public
let Secp256k1::PUBLIC_UNCOMPRESSED_SIZE: usize = 65u;
```

`secp256k1` 未压缩 SEC 1 公钥长度（65 字节）。

#### `Secp256k1::SECRET_SIZE`

```ae
@public
let Secp256k1::SECRET_SIZE: usize = 32u;
```

`secp256k1` 私钥标量长度（32 字节）。

#### `Secp256k1::SHARED_SIZE`

```ae
@public
let Secp256k1::SHARED_SIZE: usize = 32u;
```

`secp256k1` ECDH 共享密钥长度（32 字节）。

#### `Secp256k1::SIGNATURE_SIZE`

```ae
@public
let Secp256k1::SIGNATURE_SIZE: usize = 64u;
```

`secp256k1` ECDSA / BIP-340 Schnorr 签名长度（64 字节）。

#### `Secp256k1::XONLY_PUBLIC_SIZE`

```ae
@public
let Secp256k1::XONLY_PUBLIC_SIZE: usize = 32u;
```

`secp256k1` BIP-340 x-only 公钥长度（32 字节）。

#### `Secp256k1::compress_public`

```ae
@public
func Secp256k1::compress_public(public_key: Slice$[u8]): Result$[[33u]u8, Error]
```

校验并转换 `secp256k1` 公钥（兼容 33/65 字节 SEC 1 格式）为 33 字节压缩编码。

#### `Secp256k1::decompress_public`

```ae
@public
func Secp256k1::decompress_public(public_key: Slice$[u8]): Result$[[65u]u8, Error]
```

校验并转换 `secp256k1` 公钥（兼容 33/65 字节 SEC 1 格式）为 65 字节未压缩编码。

#### `Secp256k1::diffie_hellman`

```ae
@public
func Secp256k1::diffie_hellman(secret: [32u]u8, peer_public: Slice$[u8]): Result$[[32u]u8, Error]
```

执行 `secp256k1` ECDH 密钥交换，返回 32 字节共享点 `x` 坐标。

#### `Secp256k1::generate_keypair`

```ae
@public
func Secp256k1::generate_keypair(rng: &Random): Secp256k1Keypair
```

使用 `rng` 拒绝采样生成一对合法的 `secp256k1` 密钥对。

#### `Secp256k1::keypair_of_secret`

```ae
@public
func Secp256k1::keypair_of_secret(secret: [32u]u8): Result$[Secp256k1Keypair, Error]
```

从 32 字节私钥构造 `secp256k1` 密钥对；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `Secp256k1::public_compressed_of_secret`

```ae
@public
func Secp256k1::public_compressed_of_secret(secret: [32u]u8): Result$[[33u]u8, Error]
```

从 32 字节私钥派生 33 字节压缩 SEC 1 公钥；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `Secp256k1::public_of_secret`

```ae
@public
func Secp256k1::public_of_secret(secret: [32u]u8): Result$[[65u]u8, Error]
```

从 32 字节私钥派生 65 字节未压缩 SEC 1 公钥；私钥非法时返回 `ERR_INVALID_PARAM`。

#### `Secp256k1::schnorr_sign`

```ae
@public
func Secp256k1::schnorr_sign(secret: [32u]u8, message: Slice$[u8]): Result$[[64u]u8, Error]
```

生成确定性 BIP-340 Schnorr 签名（`aux_rand` 固定为全零 32 字节）。

#### `Secp256k1::schnorr_sign_with_aux`

```ae
@public
func Secp256k1::schnorr_sign_with_aux(
    secret: [32u]u8,
    message: Slice$[u8],
    aux_rand: [32u]u8
): Result$[[64u]u8, Error]
```

使用显式 32 字节辅助随机熵 `aux_rand` 生成 64 字节 BIP-340 Schnorr 签名（`R.x || s`）。

#### `Secp256k1::schnorr_sign_with_random`

```ae
@public
func Secp256k1::schnorr_sign_with_random(
    secret: [32u]u8,
    message: Slice$[u8],
    rng: &Random
): Result$[[64u]u8, Error]
```

使用 `rng` 提供的 32 字节辅助熵生成 BIP-340 Schnorr 签名（按 BIP-340 推荐防故障注入攻击）。

#### `Secp256k1::schnorr_verify`

```ae
@public
func Secp256k1::schnorr_verify(
    xonly_public: [32u]u8,
    message: Slice$[u8],
    signature: [64u]u8
): Status$[Error]
```

校验 32 字节 x-only 公钥与 64 字节 BIP-340 Schnorr 签名。

#### `Secp256k1::sign`

```ae
@public
func Secp256k1::sign(secret: [32u]u8, message: Slice$[u8]): Result$[[64u]u8, Error]
```

使用 SHA-256 与 RFC 6979 确定性 Nonce 对 `message` 生成 64 字节低 S 规范化 ECDSA 签名（`r || s`）。

#### `Secp256k1::sign_prehashed`

```ae
@public
func Secp256k1::sign_prehashed(secret: [32u]u8, digest: [32u]u8): Result$[[64u]u8, Error]
```

使用 RFC 6979 确定性 Nonce 对预哈希 32 字节摘要生成 64 字节低 S 规范化 ECDSA 签名（`r || s`）。

#### `Secp256k1::sign_with_random`

```ae
@public
func Secp256k1::sign_with_random(secret: [32u]u8, message: Slice$[u8], rng: &Random): Result$[[64u]u8, Error]
```

使用 SHA-256 与 RFC 6979 §3.6 混合随机熵对 `message` 生成低 S 规范化 ECDSA 签名。

#### `Secp256k1::verify`

```ae
@public
func Secp256k1::verify(public_key: Slice$[u8], message: Slice$[u8], signature: [64u]u8): Status$[Error]
```

使用 SHA-256 校验 `message` 的 `secp256k1` ECDSA 签名（公钥兼容 33/65 字节 SEC 1 格式）。

#### `Secp256k1::verify_prehashed`

```ae
@public
func Secp256k1::verify_prehashed(public_key: Slice$[u8], digest: [32u]u8, signature: [64u]u8): Status$[Error]
```

校验预哈希 32 字节摘要的 `secp256k1` ECDSA 签名（公钥兼容 33/65 字节 SEC 1 格式）。

#### `Secp256k1::xonly_public_of_secret`

```ae
@public
func Secp256k1::xonly_public_of_secret(secret: [32u]u8): Result$[[32u]u8, Error]
```

从 32 字节私钥派生 32 字节 BIP-340 x-only 公钥（仅含 `x` 坐标）；私钥非法时返回 `ERR_INVALID_PARAM`。

### `struct Secp256k1Keypair`

```ae
@public
struct Secp256k1Keypair {
    secret: [32u]u8,
    public: [65u]u8,
}
```

`secp256k1` 密钥对（32 字节私钥与 65 字节未压缩 SEC 1 公钥）。

#### Fields
- `secret`: 32 字节大端私钥标量（满足 `1 <= d < n`，销毁前请调用 `secure_zero`）。
- `public`: 65 字节未压缩 SEC 1 公钥（`0x04 || x || y`）。

### `struct Sha1`

```ae
@public
struct Sha1 {
    // private fields
}
```

SHA-1 流式哈希状态（FIPS 180-4）。

> 警告：SHA-1 已不再抗碰撞，仅用于兼容旧协议（如 Git、TOTP/HMAC-SHA1 等），切勿用于新的数字签名或内容完整性保护。

#### `Sha1::BLOCK_SIZE`

```ae
@public
let Sha1::BLOCK_SIZE: usize = 64u;
```

SHA-1 分组长度（64 字节）。

#### `Sha1::DIGEST_SIZE`

```ae
@public
let Sha1::DIGEST_SIZE: usize = 20u;
```

SHA-1 摘要长度（20 字节）。

#### `Sha1::finish`

```ae
@public
func Sha1::finish(h: &readonly Sha1): [20u]u8
```

计算当前 SHA-1 摘要（不修改 `h` 的内部状态）。

#### `Sha1::hash`

```ae
@public
func Sha1::hash(data: Slice$[u8]): [20u]u8
```

一次性计算输入切片的 SHA-1 摘要。

#### `Sha1::make`

```ae
@public
func Sha1::make(): Sha1
```

构造初始 SHA-1 流式哈希器。

#### `Sha1::reset`

```ae
@public
func Sha1::reset(h: &Sha1)
```

将 SHA-1 状态重置为初始值。

#### `Sha1::update`

```ae
@public
func Sha1::update(h: &Sha1, data: Slice$[u8])
```

向 SHA-1 状态追加输入字节。

#### `Sha1::write`

```ae
@public
func Sha1::write(h: &Sha1, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-1 哈希状态并返回写入字节数。

### `struct Sha224`

```ae
@public
struct Sha224 {
    // private fields
}
```

SHA-224 流式哈希状态（FIPS 180-4）。

#### `Sha224::BLOCK_SIZE`

```ae
@public
let Sha224::BLOCK_SIZE: usize = 64u;
```

SHA-224 分组长度（64 字节）。

#### `Sha224::DIGEST_SIZE`

```ae
@public
let Sha224::DIGEST_SIZE: usize = 28u;
```

SHA-224 摘要长度（28 字节）。

#### `Sha224::finish`

```ae
@public
func Sha224::finish(h: &readonly Sha224): [28u]u8
```

计算当前 SHA-224 摘要（不修改 `h` 的内部状态）。

#### `Sha224::hash`

```ae
@public
func Sha224::hash(data: Slice$[u8]): [28u]u8
```

一次性计算输入切片的 SHA-224 摘要。

#### `Sha224::make`

```ae
@public
func Sha224::make(): Sha224
```

构造初始 SHA-224 流式哈希器。

#### `Sha224::reset`

```ae
@public
func Sha224::reset(h: &Sha224)
```

重置 SHA-224 状态。

#### `Sha224::update`

```ae
@public
func Sha224::update(h: &Sha224, data: Slice$[u8])
```

向 SHA-224 状态追加输入字节。

#### `Sha224::write`

```ae
@public
func Sha224::write(h: &Sha224, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-224 哈希状态。

### `struct Sha256`

```ae
@public
struct Sha256 {
    // private fields
}
```

SHA-256 流式哈希状态（FIPS 180-4）。

#### `Sha256::BLOCK_SIZE`

```ae
@public
let Sha256::BLOCK_SIZE: usize = 64u;
```

SHA-256 分组长度（64 字节）。

#### `Sha256::DIGEST_SIZE`

```ae
@public
let Sha256::DIGEST_SIZE: usize = 32u;
```

SHA-256 摘要长度（32 字节）。

#### `Sha256::finish`

```ae
@public
func Sha256::finish(h: &readonly Sha256): [32u]u8
```

计算当前 SHA-256 摘要（不修改 `h` 的内部状态）。

#### `Sha256::hash`

```ae
@public
func Sha256::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 SHA-256 摘要。

#### `Sha256::make`

```ae
@public
func Sha256::make(): Sha256
```

构造初始 SHA-256 流式哈希器。

#### `Sha256::reset`

```ae
@public
func Sha256::reset(h: &Sha256)
```

重置 SHA-256 状态。

#### `Sha256::update`

```ae
@public
func Sha256::update(h: &Sha256, data: Slice$[u8])
```

向 SHA-256 状态追加输入字节。

#### `Sha256::write`

```ae
@public
func Sha256::write(h: &Sha256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-256 哈希状态。

### `struct Sha384`

```ae
@public
struct Sha384 {
    // private fields
}
```

SHA-384 流式哈希状态（FIPS 180-4）。

#### `Sha384::BLOCK_SIZE`

```ae
@public
let Sha384::BLOCK_SIZE: usize = 128u;
```

SHA-384 分组长度（128 字节）。

#### `Sha384::DIGEST_SIZE`

```ae
@public
let Sha384::DIGEST_SIZE: usize = 48u;
```

SHA-384 摘要长度（48 字节）。

#### `Sha384::finish`

```ae
@public
func Sha384::finish(h: &readonly Sha384): [48u]u8
```

计算当前 SHA-384 摘要（不修改 `h` 的内部状态）。

#### `Sha384::hash`

```ae
@public
func Sha384::hash(data: Slice$[u8]): [48u]u8
```

一次性计算输入切片的 SHA-384 摘要。

#### `Sha384::make`

```ae
@public
func Sha384::make(): Sha384
```

构造初始 SHA-384 流式哈希器。

#### `Sha384::reset`

```ae
@public
func Sha384::reset(h: &Sha384)
```

重置 SHA-384 状态。

#### `Sha384::update`

```ae
@public
func Sha384::update(h: &Sha384, data: Slice$[u8])
```

向 SHA-384 状态追加输入字节。

#### `Sha384::write`

```ae
@public
func Sha384::write(h: &Sha384, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-384 哈希状态。

### `struct Sha3_224`

```ae
@public
struct Sha3_224 {
    // private fields
}
```

SHA3-224 流式哈希状态（FIPS 202）。

#### `Sha3_224::BLOCK_SIZE`

```ae
@public
let Sha3_224::BLOCK_SIZE: usize = 144u;
```

SHA3-224 速率分组长度（144 字节）。

#### `Sha3_224::DIGEST_SIZE`

```ae
@public
let Sha3_224::DIGEST_SIZE: usize = 28u;
```

SHA3-224 摘要长度（28 字节）。

#### `Sha3_224::finish`

```ae
@public
func Sha3_224::finish(h: &readonly Sha3_224): [28u]u8
```

计算当前 SHA3-224 摘要（不修改 `h` 的内部状态）。

#### `Sha3_224::hash`

```ae
@public
func Sha3_224::hash(data: Slice$[u8]): [28u]u8
```

一次性计算输入切片的 SHA3-224 摘要。

#### `Sha3_224::make`

```ae
@public
func Sha3_224::make(): Sha3_224
```

构造初始 SHA3-224 流式哈希器。

#### `Sha3_224::reset`

```ae
@public
func Sha3_224::reset(h: &Sha3_224)
```

重置 SHA3-224 状态。

#### `Sha3_224::update`

```ae
@public
func Sha3_224::update(h: &Sha3_224, data: Slice$[u8])
```

向 SHA3-224 状态追加输入字节。

#### `Sha3_224::write`

```ae
@public
func Sha3_224::write(h: &Sha3_224, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA3-224 哈希状态。

### `struct Sha3_256`

```ae
@public
struct Sha3_256 {
    // private fields
}
```

SHA3-256 流式哈希状态（FIPS 202）。

#### `Sha3_256::BLOCK_SIZE`

```ae
@public
let Sha3_256::BLOCK_SIZE: usize = 136u;
```

SHA3-256 速率分组长度（136 字节）。

#### `Sha3_256::DIGEST_SIZE`

```ae
@public
let Sha3_256::DIGEST_SIZE: usize = 32u;
```

SHA3-256 摘要长度（32 字节）。

#### `Sha3_256::finish`

```ae
@public
func Sha3_256::finish(h: &readonly Sha3_256): [32u]u8
```

计算当前 SHA3-256 摘要（不修改 `h` 的内部状态）。

#### `Sha3_256::hash`

```ae
@public
func Sha3_256::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 SHA3-256 摘要。

#### `Sha3_256::make`

```ae
@public
func Sha3_256::make(): Sha3_256
```

构造初始 SHA3-256 流式哈希器。

#### `Sha3_256::reset`

```ae
@public
func Sha3_256::reset(h: &Sha3_256)
```

重置 SHA3-256 状态。

#### `Sha3_256::update`

```ae
@public
func Sha3_256::update(h: &Sha3_256, data: Slice$[u8])
```

向 SHA3-256 状态追加输入字节。

#### `Sha3_256::write`

```ae
@public
func Sha3_256::write(h: &Sha3_256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA3-256 哈希状态。

### `struct Sha3_384`

```ae
@public
struct Sha3_384 {
    // private fields
}
```

SHA3-384 流式哈希状态（FIPS 202）。

#### `Sha3_384::BLOCK_SIZE`

```ae
@public
let Sha3_384::BLOCK_SIZE: usize = 104u;
```

SHA3-384 速率分组长度（104 字节）。

#### `Sha3_384::DIGEST_SIZE`

```ae
@public
let Sha3_384::DIGEST_SIZE: usize = 48u;
```

SHA3-384 摘要长度（48 字节）。

#### `Sha3_384::finish`

```ae
@public
func Sha3_384::finish(h: &readonly Sha3_384): [48u]u8
```

计算当前 SHA3-384 摘要（不修改 `h` 的内部状态）。

#### `Sha3_384::hash`

```ae
@public
func Sha3_384::hash(data: Slice$[u8]): [48u]u8
```

一次性计算输入切片的 SHA3-384 摘要。

#### `Sha3_384::make`

```ae
@public
func Sha3_384::make(): Sha3_384
```

构造初始 SHA3-384 流式哈希器。

#### `Sha3_384::reset`

```ae
@public
func Sha3_384::reset(h: &Sha3_384)
```

重置 SHA3-384 状态。

#### `Sha3_384::update`

```ae
@public
func Sha3_384::update(h: &Sha3_384, data: Slice$[u8])
```

向 SHA3-384 状态追加输入字节。

#### `Sha3_384::write`

```ae
@public
func Sha3_384::write(h: &Sha3_384, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA3-384 哈希状态。

### `struct Sha3_512`

```ae
@public
struct Sha3_512 {
    // private fields
}
```

SHA3-512 流式哈希状态（FIPS 202）。

#### `Sha3_512::BLOCK_SIZE`

```ae
@public
let Sha3_512::BLOCK_SIZE: usize = 72u;
```

SHA3-512 速率分组长度（72 字节）。

#### `Sha3_512::DIGEST_SIZE`

```ae
@public
let Sha3_512::DIGEST_SIZE: usize = 64u;
```

SHA3-512 摘要长度（64 字节）。

#### `Sha3_512::finish`

```ae
@public
func Sha3_512::finish(h: &readonly Sha3_512): [64u]u8
```

计算当前 SHA3-512 摘要（不修改 `h` 的内部状态）。

#### `Sha3_512::hash`

```ae
@public
func Sha3_512::hash(data: Slice$[u8]): [64u]u8
```

一次性计算输入切片的 SHA3-512 摘要。

#### `Sha3_512::make`

```ae
@public
func Sha3_512::make(): Sha3_512
```

构造初始 SHA3-512 流式哈希器。

#### `Sha3_512::reset`

```ae
@public
func Sha3_512::reset(h: &Sha3_512)
```

重置 SHA3-512 状态。

#### `Sha3_512::update`

```ae
@public
func Sha3_512::update(h: &Sha3_512, data: Slice$[u8])
```

向 SHA3-512 状态追加输入字节。

#### `Sha3_512::write`

```ae
@public
func Sha3_512::write(h: &Sha3_512, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA3-512 哈希状态。

### `struct Sha512`

```ae
@public
struct Sha512 {
    // private fields
}
```

SHA-512 流式哈希状态（FIPS 180-4）。

#### `Sha512::BLOCK_SIZE`

```ae
@public
let Sha512::BLOCK_SIZE: usize = 128u;
```

SHA-512 分组长度（128 字节）。

#### `Sha512::DIGEST_SIZE`

```ae
@public
let Sha512::DIGEST_SIZE: usize = 64u;
```

SHA-512 摘要长度（64 字节）。

#### `Sha512::finish`

```ae
@public
func Sha512::finish(h: &readonly Sha512): [64u]u8
```

计算当前 SHA-512 摘要（不修改 `h` 的内部状态）。

#### `Sha512::hash`

```ae
@public
func Sha512::hash(data: Slice$[u8]): [64u]u8
```

一次性计算输入切片的 SHA-512 摘要。

#### `Sha512::make`

```ae
@public
func Sha512::make(): Sha512
```

构造初始 SHA-512 流式哈希器。

#### `Sha512::reset`

```ae
@public
func Sha512::reset(h: &Sha512)
```

重置 SHA-512 状态。

#### `Sha512::update`

```ae
@public
func Sha512::update(h: &Sha512, data: Slice$[u8])
```

向 SHA-512 状态追加输入字节。

#### `Sha512::write`

```ae
@public
func Sha512::write(h: &Sha512, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-512 哈希状态。

### `struct Sha512_256`

```ae
@public
struct Sha512_256 {
    // private fields
}
```

SHA-512/256 流式哈希状态（FIPS 180-4，在 64 位平台上通常快于 SHA-256 且天然免疫长度扩展攻击）。

#### `Sha512_256::BLOCK_SIZE`

```ae
@public
let Sha512_256::BLOCK_SIZE: usize = 128u;
```

SHA-512/256 分组长度（128 字节）。

#### `Sha512_256::DIGEST_SIZE`

```ae
@public
let Sha512_256::DIGEST_SIZE: usize = 32u;
```

SHA-512/256 摘要长度（32 字节）。

#### `Sha512_256::finish`

```ae
@public
func Sha512_256::finish(h: &readonly Sha512_256): [32u]u8
```

计算当前 SHA-512/256 摘要（不修改 `h` 的内部状态）。

#### `Sha512_256::hash`

```ae
@public
func Sha512_256::hash(data: Slice$[u8]): [32u]u8
```

一次性计算输入切片的 SHA-512/256 摘要。

#### `Sha512_256::make`

```ae
@public
func Sha512_256::make(): Sha512_256
```

构造初始 SHA-512/256 流式哈希器。

#### `Sha512_256::reset`

```ae
@public
func Sha512_256::reset(h: &Sha512_256)
```

重置 SHA-512/256 状态。

#### `Sha512_256::update`

```ae
@public
func Sha512_256::update(h: &Sha512_256, data: Slice$[u8])
```

向 SHA-512/256 状态追加输入字节。

#### `Sha512_256::write`

```ae
@public
func Sha512_256::write(h: &Sha512_256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 SHA-512/256 哈希状态。

### `struct Shake128`

```ae
@public
struct Shake128 {
    // private fields
}
```

SHAKE128 可扩展输出函数（XOF，FIPS 202）。

#### `Shake128::BLOCK_SIZE`

```ae
@public
let Shake128::BLOCK_SIZE: usize = 168u;
```

SHAKE128 速率分组长度（168 字节）。

#### `Shake128::hash`

```ae
@public
func Shake128::hash(data: Slice$[u8], dst: MutSlice$[u8])
```

一次性计算输入切片的 SHAKE128 输出并写入 `dst`。

#### `Shake128::make`

```ae
@public
func Shake128::make(): Shake128
```

构造初始 SHAKE128 状态。

#### `Shake128::reset`

```ae
@public
func Shake128::reset(h: &Shake128)
```

重置 SHAKE128 状态（可重新吸收输入）。

#### `Shake128::squeeze`

```ae
@public
func Shake128::squeeze(h: &Shake128, dst: MutSlice$[u8])
```

从 SHAKE128 挤出任意长度输出到 `dst`（可连续多次调用以流式读取）。

#### `Shake128::update`

```ae
@public
func Shake128::update(h: &Shake128, data: Slice$[u8])
```

向 SHAKE128 吸收输入字节；若已开始 `squeeze` 则触发 `trap`。

#### `Shake128::write`

```ae
@public
func Shake128::write(h: &Shake128, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：向 SHAKE128 吸收输入字节。

### `struct Shake256`

```ae
@public
struct Shake256 {
    // private fields
}
```

SHAKE256 可扩展输出函数（XOF，FIPS 202）。

#### `Shake256::BLOCK_SIZE`

```ae
@public
let Shake256::BLOCK_SIZE: usize = 136u;
```

SHAKE256 速率分组长度（136 字节）。

#### `Shake256::hash`

```ae
@public
func Shake256::hash(data: Slice$[u8], dst: MutSlice$[u8])
```

一次性计算输入切片的 SHAKE256 输出并写入 `dst`。

#### `Shake256::make`

```ae
@public
func Shake256::make(): Shake256
```

构造初始 SHAKE256 状态。

#### `Shake256::reset`

```ae
@public
func Shake256::reset(h: &Shake256)
```

重置 SHAKE256 状态（可重新吸收输入）。

#### `Shake256::squeeze`

```ae
@public
func Shake256::squeeze(h: &Shake256, dst: MutSlice$[u8])
```

从 SHAKE256 挤出任意长度输出到 `dst`（可连续多次调用以流式读取）。

#### `Shake256::update`

```ae
@public
func Shake256::update(h: &Shake256, data: Slice$[u8])
```

向 SHAKE256 吸收输入字节；若已开始 `squeeze` 则触发 `trap`。

#### `Shake256::write`

```ae
@public
func Shake256::write(h: &Shake256, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：向 SHAKE256 吸收输入字节。

### `struct SplitMix64`

```ae
@public
struct SplitMix64 {
    // private fields
}
```

SplitMix64 非密码学 64 位伪随机数生成器（常用于种子展开与轻量模拟，对接 `core::Random`）。

#### `SplitMix64::as_random`

```ae
@public
func SplitMix64::as_random(r: &SplitMix64): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `SplitMix64::fill`

```ae
@public
func SplitMix64::fill(r: &SplitMix64, dst: MutSlice$[u8])
```

填充伪随机字节到 `dst`（实现 `core::Random` 契约）。

#### `SplitMix64::make`

```ae
@public
func SplitMix64::make(seed: u64): SplitMix64
```

使用 64 位种子构造 SplitMix64。

#### `SplitMix64::next_u64`

```ae
@public
func SplitMix64::next_u64(r: &SplitMix64): u64
```

生成下一个 64 位伪随机整数。

### `struct WeightedAliasTable`

```ae
@public
struct WeightedAliasTable {
    // private fields
}
```

基于 Vose Alias Method 的 `O(1)` 离散加权采样表（显式 `core::Allocator`）。

#### Ownership
由 `WeightedAliasTable::new` 创建，使用完毕后须调用 `WeightedAliasTable::destroy` 归还内存（幂等）。

#### `WeightedAliasTable::destroy`

```ae
@public
func WeightedAliasTable::destroy(t: &WeightedAliasTable)
```

销毁别名采样表并归还内存（幂等）。

#### `WeightedAliasTable::len`

```ae
@public
func WeightedAliasTable::len(t: &readonly WeightedAliasTable): usize
```

返回别名采样表的类别数量。

#### `WeightedAliasTable::new`

```ae
@public
func WeightedAliasTable::new(alloc: Allocator, weights: Slice$[f64]): Result$[WeightedAliasTable, Error]
```

使用显式 `alloc` 根据非负浮点权重 `weights` 构建 Vose Alias 采样表（构建 `O(n)`，单次采样 `O(1)`）。

当 `weights` 为空、任一权重非有限/为负或总权重非有限/`<= 0.0` 时返回 `ERR_INVALID_PARAM`；内存不足时返回 `ERR_OUT_OF_MEMORY`。

#### `WeightedAliasTable::sample`

```ae
@public
func WeightedAliasTable::sample(t: &readonly WeightedAliasTable, rng: &Random): usize
```

以 `O(1)` 时间复杂度从别名表中采样一个下标。

##### Traps
当对已销毁的空表调用时触发 `trap`。

### `struct X25519`

```ae
@public
struct X25519;
```

X25519 椭圆曲线密钥交换算法（RFC 7748）。

#### `X25519::KEY_SIZE`

```ae
@public
let X25519::KEY_SIZE: usize = 32u;
```

X25519 私钥、公钥与共享密钥长度（32 字节）。

#### `X25519::diffie_hellman`

```ae
@public
func X25519::diffie_hellman(secret: [32u]u8, peer_public: [32u]u8): Result$[[32u]u8, Error]
```

执行 X25519 Diffie-Hellman 密钥交换；若结果为全零低阶点则返回 `ERR_LOW_ORDER_POINT`。

#### `X25519::keypair_of_secret`

```ae
@public
func X25519::keypair_of_secret(secret: [32u]u8): X25519Keypair
```

从 32 字节高熵私钥种子构造 X25519 密钥对。

#### `X25519::public_of_secret`

```ae
@public
func X25519::public_of_secret(secret: [32u]u8): [32u]u8
```

从 32 字节私钥派生对应的 X25519 公钥（基点 `u = 9`）。

#### `X25519::scalarmult`

```ae
@public
func X25519::scalarmult(scalar: [32u]u8, u_coord: [32u]u8): [32u]u8
```

执行原始 RFC 7748 `X25519(scalar, u_coord)` 标量乘法（含标量钳位，常量时间 Montgomery Ladder）。

> 安全提示：常规密钥交换请优先使用 `X25519::diffie_hellman`，它会自动拒绝导致全零共享密钥的低阶点。

### `struct X25519Keypair`

```ae
@public
struct X25519Keypair {
    secret: [32u]u8,
    public: [32u]u8,
}
```

X25519 密钥对（32 字节私钥与 32 字节公钥）。

#### Fields
- `secret`: 32 字节私钥标量种子（请妥善保管并在释放前调用 `secure_zero`）。
- `public`: 对应的 32 字节 X25519 公钥。

### `struct XChaCha20`

```ae
@public
struct XChaCha20 {
    // private fields
}
```

XChaCha20 扩展 Nonce 流密码状态（32 字节密钥，24 字节 Nonce，适合随机 Nonce 场景）。

#### `XChaCha20::BLOCK_SIZE`

```ae
@public
let XChaCha20::BLOCK_SIZE: usize = 64u;
```

XChaCha20 分组长度（64 字节）。

#### `XChaCha20::KEY_SIZE`

```ae
@public
let XChaCha20::KEY_SIZE: usize = 32u;
```

XChaCha20 密钥长度（32 字节）。

#### `XChaCha20::NONCE_SIZE`

```ae
@public
let XChaCha20::NONCE_SIZE: usize = 24u;
```

XChaCha20 Nonce 长度（24 字节）。

#### `XChaCha20::apply_keystream`

```ae
@public
func XChaCha20::apply_keystream(c: &XChaCha20, data: MutSlice$[u8])
```

将 XChaCha20 密钥流原地异或到 `data`。

#### `XChaCha20::make`

```ae
@public
func XChaCha20::make(key: [32u]u8, nonce: [24u]u8, counter: u32): XChaCha20
```

使用 32 字节密钥、24 字节 Nonce 与初始块计数器构造 XChaCha20 流密码。

#### `XChaCha20::seek`

```ae
@public
func XChaCha20::seek(c: &XChaCha20, block_counter: u32)
```

设置 XChaCha20 块计数器。

#### `XChaCha20::xor_bytes`

```ae
@public
func XChaCha20::xor_bytes(c: &XChaCha20, src: Slice$[u8], dst: MutSlice$[u8])
```

将 `src` 与 XChaCha20 密钥流异或并写入 `dst`；要求 `dst.len == src.len`。

### `struct XChaCha20Poly1305`

```ae
@public
struct XChaCha20Poly1305 {
    // private fields
}
```

XChaCha20-Poly1305 扩展 Nonce 认证加密器（32 字节密钥，24 字节 Nonce，16 字节标签，可安全使用随机 Nonce）。

#### `XChaCha20Poly1305::KEY_SIZE`

```ae
@public
let XChaCha20Poly1305::KEY_SIZE: usize = 32u;
```

XChaCha20-Poly1305 密钥长度（32 字节）。

#### `XChaCha20Poly1305::NONCE_SIZE`

```ae
@public
let XChaCha20Poly1305::NONCE_SIZE: usize = 24u;
```

XChaCha20-Poly1305 Nonce 长度（24 字节）。

#### `XChaCha20Poly1305::TAG_SIZE`

```ae
@public
let XChaCha20Poly1305::TAG_SIZE: usize = 16u;
```

XChaCha20-Poly1305 认证标签长度（16 字节）。

#### `XChaCha20Poly1305::make`

```ae
@public
func XChaCha20Poly1305::make(key: [32u]u8): XChaCha20Poly1305
```

使用 32 字节密钥构造 XChaCha20-Poly1305 认证加密器。

#### `XChaCha20Poly1305::open`

```ae
@public
func XChaCha20Poly1305::open(
    aead: &readonly XChaCha20Poly1305,
    nonce: [24u]u8,
    ad: Slice$[u8],
    ciphertext_and_tag: Slice$[u8],
    dst: MutSlice$[u8]
): Status$[Error]
```

校验并解密 `ciphertext_and_tag`（`密文 || 16字节标签`）到 `dst`。

#### `XChaCha20Poly1305::open_in_place`

```ae
@public
func XChaCha20Poly1305::open_in_place(
    aead: &readonly XChaCha20Poly1305,
    nonce: [24u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8],
    tag: [16u]u8
): Status$[Error]
```

先以常量时间校验 16 字节认证标签，通过后再原地解密 `buffer`。

#### `XChaCha20Poly1305::seal`

```ae
@public
func XChaCha20Poly1305::seal(
    aead: &readonly XChaCha20Poly1305,
    nonce: [24u]u8,
    ad: Slice$[u8],
    plaintext: Slice$[u8],
    dst: MutSlice$[u8]
): Status$[Error]
```

加密 `plaintext` 并将 `密文 || 16字节标签` 写入 `dst`（要求 `dst.len == plaintext.len + 16`）。

#### `XChaCha20Poly1305::seal_in_place`

```ae
@public
func XChaCha20Poly1305::seal_in_place(
    aead: &readonly XChaCha20Poly1305,
    nonce: [24u]u8,
    ad: Slice$[u8],
    buffer: MutSlice$[u8]
): [16u]u8
```

原地加密 `buffer` 并返回 16 字节认证标签。

### `struct Xoshiro256PlusPlus`

```ae
@public
struct Xoshiro256PlusPlus {
    // private fields
}
```

Xoshiro256++ 高速非密码学伪随机数生成器（周期 `2^256 - 1`，全 64 位统计质量极佳，对接 `core::Random`）。

#### `Xoshiro256PlusPlus::as_random`

```ae
@public
func Xoshiro256PlusPlus::as_random(r: &Xoshiro256PlusPlus): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `Xoshiro256PlusPlus::fill`

```ae
@public
func Xoshiro256PlusPlus::fill(r: &Xoshiro256PlusPlus, dst: MutSlice$[u8])
```

填充伪随机字节到 `dst`（实现 `core::Random` 契约）。

#### `Xoshiro256PlusPlus::jump`

```ae
@public
func Xoshiro256PlusPlus::jump(r: &Xoshiro256PlusPlus)
```

将状态向前跳跃 `2^128` 步，用于并行任务派生无重叠子流。

#### `Xoshiro256PlusPlus::make`

```ae
@public
func Xoshiro256PlusPlus::make(seed: u64): Xoshiro256PlusPlus
```

通过 SplitMix64 展开 64 位种子构造 Xoshiro256++。

#### `Xoshiro256PlusPlus::next_u64`

```ae
@public
func Xoshiro256PlusPlus::next_u64(r: &Xoshiro256PlusPlus): u64
```

生成下一个 64 位伪随机整数。

#### `Xoshiro256PlusPlus::of_state`

```ae
@public
func Xoshiro256PlusPlus::of_state(state: [4u]u64): Xoshiro256PlusPlus
```

直接以 256 位非全零状态构造 Xoshiro256++（全零状态将触发 `trap`）。

### `struct Xoshiro256StarStar`

```ae
@public
struct Xoshiro256StarStar {
    // private fields
}
```

`Xoshiro256**` 高速非密码学伪随机数生成器（周期 `2^256 - 1`，对接 `core::Random`）。

#### `Xoshiro256StarStar::as_random`

```ae
@public
func Xoshiro256StarStar::as_random(r: &Xoshiro256StarStar): Random
```

借出 `core::Random` 通用随机数接口视图。

#### `Xoshiro256StarStar::fill`

```ae
@public
func Xoshiro256StarStar::fill(r: &Xoshiro256StarStar, dst: MutSlice$[u8])
```

填充伪随机字节到 `dst`（实现 `core::Random` 契约）。

#### `Xoshiro256StarStar::jump`

```ae
@public
func Xoshiro256StarStar::jump(r: &Xoshiro256StarStar)
```

将状态向前跳跃 `2^128` 步。

#### `Xoshiro256StarStar::make`

```ae
@public
func Xoshiro256StarStar::make(seed: u64): Xoshiro256StarStar
```

通过 SplitMix64 展开 64 位种子构造 Xoshiro256**。

#### `Xoshiro256StarStar::next_u64`

```ae
@public
func Xoshiro256StarStar::next_u64(r: &Xoshiro256StarStar): u64
```

生成下一个 64 位伪随机整数。

#### `Xoshiro256StarStar::of_state`

```ae
@public
func Xoshiro256StarStar::of_state(state: [4u]u64): Xoshiro256StarStar
```

直接以 256 位非全零状态构造 Xoshiro256**（全零状态将触发 `trap`）。

### `struct XxHash3`

```ae
@public
struct XxHash3 {
    // private fields
}
```

XXH3 64 位高速非密码学流式哈希器（基于 `u64::mul_hi` 硬件加速）。

#### `XxHash3::finish`

```ae
@public
func XxHash3::finish(h: &readonly XxHash3): u64
```

计算当前 XXH3（64 位）哈希值（不修改状态）。

#### `XxHash3::hash`

```ae
@public
func XxHash3::hash(data: Slice$[u8]): u64
```

一次性以零种子计算 XXH3（64 位）哈希值。

#### `XxHash3::hash_with_seed`

```ae
@public
func XxHash3::hash_with_seed(data: Slice$[u8], seed: u64): u64
```

一次性以指定种子计算 XXH3（64 位）哈希值。

#### `XxHash3::make`

```ae
@public
func XxHash3::make(): XxHash3
```

以零种子构造 XXH3（64 位）流式哈希器。

#### `XxHash3::make_with_seed`

```ae
@public
func XxHash3::make_with_seed(seed: u64): XxHash3
```

以指定种子构造 XXH3（64 位）流式哈希器。

#### `XxHash3::update`

```ae
@public
func XxHash3::update(h: &XxHash3, data: Slice$[u8])
```

向 XXH3（64 位）追加字节数据。

#### `XxHash3::write`

```ae
@public
func XxHash3::write(h: &XxHash3, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 XXH3 哈希器。

### `struct XxHash32`

```ae
@public
struct XxHash32 {
    // private fields
}
```

XXH32 32 位高速非密码学流式哈希器。

#### `XxHash32::finish`

```ae
@public
func XxHash32::finish(h: &readonly XxHash32): u32
```

计算当前 XXH32 哈希值（不修改状态）。

#### `XxHash32::hash`

```ae
@public
func XxHash32::hash(data: Slice$[u8]): u32
```

一次性以零种子计算 XXH32 哈希值。

#### `XxHash32::hash_with_seed`

```ae
@public
func XxHash32::hash_with_seed(data: Slice$[u8], seed: u32): u32
```

一次性以指定种子计算 XXH32 哈希值。

#### `XxHash32::make`

```ae
@public
func XxHash32::make(): XxHash32
```

以零种子构造 XXH32 流式哈希器。

#### `XxHash32::make_with_seed`

```ae
@public
func XxHash32::make_with_seed(seed: u32): XxHash32
```

以指定种子构造 XXH32 流式哈希器。

#### `XxHash32::update`

```ae
@public
func XxHash32::update(h: &XxHash32, data: Slice$[u8])
```

向 XXH32 追加字节数据。

#### `XxHash32::write`

```ae
@public
func XxHash32::write(h: &XxHash32, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 XXH32 哈希器。

### `struct XxHash3_128`

```ae
@public
struct XxHash3_128 {
    // private fields
}
```

XXH3 128 位高速非密码学流式哈希器（输出 16 字节大端规范摘要）。

#### `XxHash3_128::DIGEST_SIZE`

```ae
@public
let XxHash3_128::DIGEST_SIZE: usize = 16u;
```

XXH3_128 摘要长度（16 字节）。

#### `XxHash3_128::finish`

```ae
@public
func XxHash3_128::finish(h: &readonly XxHash3_128): [16u]u8
```

计算当前 XXH3（128 位）规范大端字节摘要（不修改状态）。

#### `XxHash3_128::hash`

```ae
@public
func XxHash3_128::hash(data: Slice$[u8]): [16u]u8
```

一次性以零种子计算 XXH3（128 位）规范大端字节摘要。

#### `XxHash3_128::hash_with_seed`

```ae
@public
func XxHash3_128::hash_with_seed(data: Slice$[u8], seed: u64): [16u]u8
```

一次性以指定种子计算 XXH3（128 位）规范大端字节摘要。

#### `XxHash3_128::make`

```ae
@public
func XxHash3_128::make(): XxHash3_128
```

以零种子构造 XXH3（128 位）流式哈希器。

#### `XxHash3_128::make_with_seed`

```ae
@public
func XxHash3_128::make_with_seed(seed: u64): XxHash3_128
```

以指定种子构造 XXH3（128 位）流式哈希器。

#### `XxHash3_128::update`

```ae
@public
func XxHash3_128::update(h: &XxHash3_128, data: Slice$[u8])
```

向 XXH3（128 位）追加字节数据。

#### `XxHash3_128::write`

```ae
@public
func XxHash3_128::write(h: &XxHash3_128, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 XXH3_128 哈希器。

### `struct XxHash64`

```ae
@public
struct XxHash64 {
    // private fields
}
```

XXH64 64 位高速非密码学流式哈希器。

#### `XxHash64::finish`

```ae
@public
func XxHash64::finish(h: &readonly XxHash64): u64
```

计算当前 XXH64 哈希值（不修改状态）。

#### `XxHash64::hash`

```ae
@public
func XxHash64::hash(data: Slice$[u8]): u64
```

一次性以零种子计算 XXH64 哈希值。

#### `XxHash64::hash_with_seed`

```ae
@public
func XxHash64::hash_with_seed(data: Slice$[u8], seed: u64): u64
```

一次性以指定种子计算 XXH64 哈希值。

#### `XxHash64::make`

```ae
@public
func XxHash64::make(): XxHash64
```

以零种子构造 XXH64 流式哈希器。

#### `XxHash64::make_with_seed`

```ae
@public
func XxHash64::make_with_seed(seed: u64): XxHash64
```

以指定种子构造 XXH64 流式哈希器。

#### `XxHash64::update`

```ae
@public
func XxHash64::update(h: &XxHash64, data: Slice$[u8])
```

向 XXH64 追加字节数据。

#### `XxHash64::write`

```ae
@public
func XxHash64::write(h: &XxHash64, data: Slice$[u8]): Result$[usize, Error]
```

实现 `core::Writer` 汇契约：将 `data` 写入 XXH64 哈希器。

## Constants

### `ERROR_DOMAIN`

```ae
@public
let ERROR_DOMAIN: &readonly ErrorDomain;
```

`ae/crypto` 专属错误域。

### `ERR_AUTH_FAILED`

```ae
@public
let ERR_AUTH_FAILED: u32 = 1_u32;
```

认证标签或 MAC 校验失败。

### `ERR_BUFFER_TOO_SMALL`

```ae
@public
let ERR_BUFFER_TOO_SMALL: u32 = 11_u32;
```

目标输出缓冲区容量不足。

### `ERR_INVALID_INPUT_LEN`

```ae
@public
let ERR_INVALID_INPUT_LEN: u32 = 6_u32;
```

输入数据长度不符合分组或协议要求。

### `ERR_INVALID_IV_LEN`

```ae
@public
let ERR_INVALID_IV_LEN: u32 = 4_u32;
```

IV 长度不符合算法要求。

### `ERR_INVALID_KEY_LEN`

```ae
@public
let ERR_INVALID_KEY_LEN: u32 = 2_u32;
```

密钥长度不符合算法要求。

### `ERR_INVALID_NONCE_LEN`

```ae
@public
let ERR_INVALID_NONCE_LEN: u32 = 3_u32;
```

Nonce 长度不符合算法要求。

### `ERR_INVALID_PADDING`

```ae
@public
let ERR_INVALID_PADDING: u32 = 5_u32;
```

填充格式非法（如 PKCS#7 解填充失败）。

### `ERR_INVALID_PARAM`

```ae
@public
let ERR_INVALID_PARAM: u32 = 7_u32;
```

算法参数超出合法范围。

### `ERR_INVALID_PUBLIC_KEY`

```ae
@public
let ERR_INVALID_PUBLIC_KEY: u32 = 9_u32;
```

公钥编码非法或不在合法群内。

### `ERR_INVALID_SIGNATURE`

```ae
@public
let ERR_INVALID_SIGNATURE: u32 = 8_u32;
```

数字签名校验失败或签名编码非法。

### `ERR_LOW_ORDER_POINT`

```ae
@public
let ERR_LOW_ORDER_POINT: u32 = 10_u32;
```

椭圆曲线密钥交换结果退化为低阶点（全零共享密钥）。

### `ERR_OUTPUT_TOO_LONG`

```ae
@public
let ERR_OUTPUT_TOO_LONG: u32 = 12_u32;
```

请求的派生或输出长度超出算法规范上限。

### `ERR_OUT_OF_MEMORY`

```ae
@public
let ERR_OUT_OF_MEMORY: u32 = 13_u32;
```

动态内存分配失败。

## Functions

### `ct_copy_if`

```ae
@public
func ct_copy_if(cond: bool, dst: MutSlice$[u8], src: Slice$[u8])
```

常量时间条件拷贝：当 `cond` 为 `true` 时将 `src` 覆盖到 `dst`，否则保持 `dst` 不变。
要求 `dst.len == src.len`，否则触发 `trap`。

### `ct_equal`

```ae
@public
func ct_equal(left: Slice$[u8], right: Slice$[u8]): bool
```

以常量时间比较两个字节切片是否逐字节相等。
长度不等时直接返回 `false`；长度相等时完整扫描全部字节，避免时序侧信道泄露。

### `ct_is_zero`

```ae
@public
func ct_is_zero(data: Slice$[u8]): bool
```

以常量时间判断字节切片是否全为零字节（空切片返回 `true`）。

### `ct_lookup_u8`

```ae
@public
func ct_lookup_u8(table: Slice$[u8], index: usize): u8
```

常量时间字节表查找：完整扫描 `table` 并返回 `table[index]`，避免依赖秘密下标的缓存时序泄露。
当 `index >= table.len` 时返回 `0_u8`。

### `ct_select_u32`

```ae
@public
func ct_select_u32(cond: bool, when_true: u32, when_false: u32): u32
```

常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。

### `ct_select_u64`

```ae
@public
func ct_select_u64(cond: bool, when_true: u64, when_false: u64): u64
```

常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。

### `ct_select_u8`

```ae
@public
func ct_select_u8(cond: bool, when_true: u8, when_false: u8): u8
```

常量时间条件选择：`cond` 为 `true` 时返回 `when_true`，否则返回 `when_false`。

### `pkcs7_pad`

```ae
@public
func pkcs7_pad(src: Slice$[u8], block_size: usize, dst: MutSlice$[u8]): Result$[usize, Error]
```

对输入切片执行 PKCS#7 填充（`block_size` 须满足 `1 <= block_size <= 255`），写入 `dst` 并返回填充后总长度。

### `pkcs7_unpad`

```ae
@public
func pkcs7_unpad(data: Slice$[u8], block_size: usize): Result$[Slice$[u8], Error]
```

以常量时间校验并移除 PKCS#7 填充（`block_size` 须满足 `1 <= block_size <= 255`），返回去除填充后的有效前缀切片。

### `sample_bernoulli`

```ae
@public
func sample_bernoulli(rng: &Random, p: f64): Result$[bool, Error]
```

按伯努利分布 `Bernoulli(p)` 采样：以概率 `p` 返回 `true`。

当 `p` 为 `NaN` 或不在 `[0.0, 1.0]` 区间内时返回 `ERR_INVALID_PARAM`。

### `sample_exp_f32`

```ae
@public
func sample_exp_f32(rng: &Random, lambda: f32): Result$[f32, Error]
```

按速率参数 `lambda` 的指数分布 `Exp(lambda)` 采样一个 `f32`（均值为 `1 / lambda`）。

当 `lambda` 非有限数或 `lambda <= 0.0` 时返回 `ERR_INVALID_PARAM`。

### `sample_exp_f64`

```ae
@public
func sample_exp_f64(rng: &Random, lambda: f64): Result$[f64, Error]
```

按速率参数 `lambda` 的指数分布 `Exp(lambda)` 采样一个 `f64`（均值为 `1 / lambda`）。

当 `lambda` 非有限数或 `lambda <= 0.0` 时返回 `ERR_INVALID_PARAM`。

### `sample_normal_f32`

```ae
@public
func sample_normal_f32(rng: &Random, mean: f32, stddev: f32): Result$[f32, Error]
```

按正态分布 `N(mean, stddev^2)` 采样一个 `f32`。

当 `mean` 或 `stddev` 非有限数，或 `stddev < 0.0` 时返回 `ERR_INVALID_PARAM`。

### `sample_normal_f64`

```ae
@public
func sample_normal_f64(rng: &Random, mean: f64, stddev: f64): Result$[f64, Error]
```

按正态分布 `N(mean, stddev^2)` 采样一个 `f64`。

当 `mean` 或 `stddev` 非有限数，或 `stddev < 0.0` 时返回 `ERR_INVALID_PARAM`。

### `sample_standard_exp_f32`

```ae
@public
func sample_standard_exp_f32(rng: &Random): f32
```

按标准指数分布 `Exp(1)` 采样一个 `f32`。

### `sample_standard_exp_f64`

```ae
@public
func sample_standard_exp_f64(rng: &Random): f64
```

按标准指数分布 `Exp(1)` 采样一个 `f64`（逆变换法 `-ln(1 - U)`）。

### `sample_standard_normal_f32`

```ae
@public
func sample_standard_normal_f32(rng: &Random): f32
```

按标准正态分布 `N(0, 1)` 采样一个 `f32`。

### `sample_standard_normal_f64`

```ae
@public
func sample_standard_normal_f64(rng: &Random): f64
```

按标准正态分布 `N(0, 1)` 采样一个 `f64`（Marsaglia 极坐标法）。

### `sample_weighted_f64`

```ae
@public
func sample_weighted_f64(rng: &Random, weights: Slice$[f64]): Result$[usize, Error]
```

按非负浮点权重切片 `weights` 执行离散加权采样，返回命中下标（零堆分配，`O(n)`）。

当 `weights` 为空、任一权重非有限或为负，或总权重非有限/`<= 0.0` 时返回 `ERR_INVALID_PARAM`。

### `sample_weighted_u64`

```ae
@public
func sample_weighted_u64(rng: &Random, weights: Slice$[u64]): Result$[usize, Error]
```

按非负整数权重切片 `weights` 执行无偏离散加权采样，返回命中下标（零堆分配，`O(n)`）。

当 `weights` 为空、权重之和溢出 `u64` 或总和为 `0` 时返回 `ERR_INVALID_PARAM`。

### `secure_zero`

```ae
@public
func secure_zero$[T](dst: &writeonly T)
```

使用易失写入与编译器屏障安全清零任意完整类型对象（含结构体填充字节）。

### `secure_zero_bytes`

```ae
@public
func secure_zero_bytes(dst: MutSlice$[u8])
```

使用易失写入与编译器屏障安全清零字节切片，防止优化器移除敏感数据擦除。
