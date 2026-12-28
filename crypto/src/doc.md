`ae/crypto` 是 aelang 官方纯算法密码学、哈希、校验和、伪随机数与概率分布采样库，零操作系统依赖（仅概率分布依赖纯算法 `ae/math`），所有公开类型与函数扁平导出在根命名空间下。

- **零隐式堆分配**：除内存困难口令派生（`Scrypt`、`Argon2` / `Argon2id`）与 `O(1)` 别名采样表（`WeightedAliasTable`）显式接收 `core::Allocator`（敏感工作区在释放前以 `volatile` 方式清零）外，其余所有算法（含 P-256/P-384/secp256k1、ML-KEM 与最高 4096 位 RSA）均为栈上值类型。
- **常量时间与侧信道防护**：提供基于 `volatile` 屏障的常量时间原语（`ct_*`）与安全擦除（`secure_zero_bytes` / `secure_zero$[T]`）；AES 采用纯代数位切片实现（零 S-box 查表）；椭圆曲线与 RSA 均采用常量时间 Montgomery 算术与固定窗口查表；ML-KEM 解封装实现恒定时间隐式拒绝；AEAD 验证失败时清零明文缓冲区。
- **与 `core` 契约无缝集成**：流式哈希、校验和与 MAC 均提供 `as_writer`（对接 `core::Writer`）；随机数生成器均提供 `fill` 与 `as_random`（对接 `core::Random`）；错误统一通过 `format_error` 格式化为 `crypto: <kind>: <message>`。
- **安全提示**：`Md5`、`Sha1`、`HmacSha1`、`Pbkdf2Sha1`、裸 CBC 模式（`Aes128Cbc` / `Aes256Cbc`）与 `Rsa::encrypt_pkcs1v15` / `decrypt_pkcs1v15` 仅保留用于历史协议与格式兼容；新设计请优先选用 `Sha256` / `Blake3`、`ChaCha20Poly1305` / `XChaCha20Poly1305` / `Aes256Gcm` / `Aes256GcmSiv`、`Argon2id`、`X25519` / `Ed25519` / `P256` / `P384`、`MlKem768` 与 `Rsa::sign_pss` / `encrypt_oaep`。

## 模块总览

| 分类 | 公开类型与函数 |
| --- | --- |
| 错误与常量时间 | `format_error`、`ERR_*`、`ct_equal`、`ct_is_zero`、`ct_select_u8` / `u32` / `u64`、`ct_copy_if`、`ct_lookup_u8`、`secure_zero_bytes`、`secure_zero` |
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
