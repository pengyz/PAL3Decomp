# CPK.json 错归属纠正：#303（2026-12-02）

## 0. 结论

`0x570A04` 不是 CPK 的 vtable，`0x0053C250` / `0x0053C2B0` 也不是 CPK 的 ctor / deleting-dtor。
三者属于一个**内嵌两个 CPK 成员的未命名 PAL3 本地类**：

- `0x0053C250`：本地类 ctor（写自己的 vptr，并对 `[this+0x10]`、`[this+0xE01CC]` 调 IAT CPK ctor）；
- `0x0053C2B0`：本地类 deleting-dtor（`call 0x53C2D0` + `test [esp+8],1` + `operator delete` + `ret 4`）；
- `0x0053C2D0`：本地类 complete-dtor（SEH 帧 + 重写自己的 vptr + 对两个内嵌 CPK 调 IAT CPK dtor + `ret 0`）。

因此本卡按 lead 书面 re-scope 执行：删除 `CPK.json` 里这三条错挂；`0x0053C2D0` **保持 skip、不新增注解条目**。`0x56ADF0`（156B 表）按 #304「先证名」从本卡摘除，不在本卡落地。

## 1. 二进制证据

### 1.1 本地类 ctor `0x0053C250`

```
  53c250:	6a ff                	push   0xffffffff            ; SEH 帧
  53c252:	68 fc 8c 56 00       	push   0x568cfc
  53c257:	64 a1 00 00 00 00    	mov    eax,fs:0x0
  53c265:	51                   	push   ecx
  53c266:	53                   	push   ebx
  53c267:	56                   	push   esi
  53c268:	8b f1                	mov    esi,ecx
  53c26b:	8b 3d 28 a4 56 00    	mov    edi,DWORD PTR ds:0x56a428   ; IAT: CPK ctor
  53c275:	8d 4e 10             	lea    ecx,[esi+0x10]
  53c278:	ff d7                	call   edi
  53c27c:	8d 8e cc 01 0e 00    	lea    ecx,[esi+0xe01cc]
  53c286:	ff d7                	call   edi
  53c28c:	c7 06 04 0a 57 00    	mov    DWORD PTR [esi],0x570a04 ; 自己的 vptr
  53c292:	89 5e 0c             	mov    DWORD PTR [esi+0xc],ebx
  53c295:	89 5e 04             	mov    DWORD PTR [esi+0x4],ebx
  53c298:	89 5e 08             	mov    DWORD PTR [esi+0x8],ebx
  53c29b:	8b c6                	mov    eax,esi
  53c2aa:	c3                   	ret
```

`0xE01CC = 0xE01BC(CPK sizeof) + 0x10`，即第二个内嵌 CPK 从 `+0x10` 起、第二个从 `+0xE01CC` 起；
两次 `call [0x56a428]` 都作用在 CPK 成员上，vptr 写在 `+0`，说明 `0x570A04` 是**本地类自己的表**。

### 1.2 本地类 complete-dtor `0x0053C2D0`

```
  53c2d0:	6a ff                	push   0xffffffff
  53c2d2:	68 2b 8d 56 00       	push   0x568d2b
  53c2de:	64 89 25 00 00 00 00 	mov    DWORD PTR fs:0x0,esp
  53c2e7:	8b f1                	mov    esi,ecx
  53c2ee:	c7 06 04 0a 57 00    	mov    DWORD PTR [esi],0x570a04
  53c2fc:	e8 1f 01 00 00       	call   0x53c420              ; 成员清理
  53c301:	8b 3d 2c a4 56 00    	mov    edi,DWORD PTR ds:0x56a42c  ; IAT: CPK dtor
  53c307:	8d 8e cc 01 0e 00    	lea    ecx,[esi+0xe01cc]
  53c312:	ff d7                	call   edi
  53c314:	8d 4e 10             	lea    ecx,[esi+0x10]
  53c31f:	ff d7                	call   edi
  53c321:	8b 4c 24 0c          	mov    ecx,DWORD PTR [esp+0xc]
  53c327:	64 89 0d 00 00 00 00 	mov    DWORD PTR fs:0x0,ecx
  53c32e:	83 c4 10             	add    esp,0x10
  53c331:	c3                   	ret
```

IAT `0x56A42C` 是导入的 `??1CPK`：析构体在 **CPK 成员**上调用导入 CPK 析构，而不是 CPK 自身。

### 1.3 deleting-dtor `0x0053C2B0`

```
  53c2b0:	56                   	push   esi
  53c2b1:	8b f1                	mov    esi,ecx
  53c2b3:	e8 18 00 00 00       	call   0x53c2d0             ; complete-dtor
  53c2b8:	f6 44 24 08 01       	test   BYTE PTR [esp+0x8],0x1
  53c2bd:	74 09                	je     0x53c2c8
  53c2bf:	56                   	push   esi
  53c2c0:	e8 4b 5a 00 00       	call   0x541d10             ; operator delete
  53c2c8:	8b c6                	mov    eax,esi
  53c2cb:	c2 04 00             	ret    0x4
```

### 1.4 plan 里已有同一判断

`data/annotations/decompile_plan/entity_decisions.json:18434`（`0x0053c2d0` 的 skip 记录）：

> `S2回滚20261122: CPK案整体错判撤销——本对dtor=内嵌CPK成员的未知PAL3本地类(GBENGINE IAT实证: ??1CPK为DLL导入, 0x53C2D0体mov edi,ds:??1CPK@@QAE@XZ+call edi=跨DLL调成员类型析构非自身)。`

本次反汇编独立复核与这条历史判断一致。

## 2. 为什么不能给 `0x0053C2D0` 补 CPK 方法条目

试补后的 `check_annotations` 原文：

```
ERROR: skip_functions[0x0053c2d0] '??1strstreambuf@std@@UAE@XZ' also exists in struct methods or functions.json — 真双注（同为定义意图）；若为声明收编形请在 plan 标 reason=declaration_only 或变参签名

1 new errors + 20 frozen (advisory), 111 warnings — FAIL
```

`0x0053C2D0` 的 plan 侧已有一条 `exclude`（name `??1strstreambuf@std@@UAE@XZ`）；
再加 struct method 会形成「真双注」。这条冲突本身就是「它不属于 CPK」的旁证：plan 早已把它排除在 CPK 之外。
因此本卡**不新增条目**，`0x53C2D0` 维持 skip。

## 3. 改了什么

只改 `data/annotations/structs/CPK.json`：

```
 data/annotations/structs/CPK.json | 47 +--------------------------------------
 1 file changed, 1 insertion(+), 46 deletions(-)
```

删除的三条：

| 条目 | 原注解 | 为什么删 |
|---|---|---|
| `methods["0x0053c250"]` | `InitPackFiles` | 实为本地类 ctor（§1.1） |
| `methods["0x0053c2b0"]` | `~CPK`（deleting） | 实为本地类 deleting-dtor（§1.3） |
| `vtables[0x00570a04]` | CPK 的 vtable | 本地类自己的表，CPK 在 SDK 头无虚函数（§1.1/§1.2） |

`vtables` 保留为空数组，避免 schema 缺键。

## 4. 读数

### 4.1 纠正前（`CPK.json` 未改，check 归档 `/tmp/check303_old.txt`）

```
0 new errors + 20 frozen(advisory), 111 warnings — PASS
WARN: N22[dtor对偶闭环]: N22a 完全形缺失/误名 36 + N22b 裸claim 14
FROZEN: skip_functions[0x0053c2b0] '_sdtor_call_dtor' also exists in struct methods or functions.json — 真双注
```

### 4.2 纠正后

```
0 new errors + 19 frozen(advisory), 110 warnings — PASS
WARN: N22[dtor对偶闭环]: N22a 完全形缺失/误名 35 + N22b 裸claim 14
```

- `skip_functions[0x0053c2b0]` 那条 frozen 真双注消失（已删错挂 method）；
- `N22a 36 → 35`：错的 dtor 对不再被计为「完全形缺失/误名」；
- `warnings 111 → 110`：其中一条是 `REF:gen 树…早于最新注解` 的时间戳提示（两次 check 之间跑过 codegen），不当作产品变化。

### 4.3 codegen / probe / tree

```
$ python3 pipeline/cli.py codegen all
S2 cpp: 168/229 ok | own-fail 61 | imported-only 0
[ERROR] probe s2 exited 1（regression_detector 对旧基线的比对；见 §4.5）
```

逐项：

| 指标 | 纠正前 | 纠正后 |
|---|---|---|
| `tree_sha`（`pal3/src` 全文件内容哈希，排除 `_manifest.json`） | `b7f9b725d1ca4a5f6280b34a6fd8dac9accd59f12f99cedd04a27b077d000074` | `b7f9b725d1ca4a5f6280b34a6fd8dac9accd59f12f99cedd04a27b077d000074` |
| census `total/ok/fail_own/imported_only` | `229/168/61/0` | `229/168/61/0` |
| `sum(errors)` | `501` | `501` |
| `pal3/src/Misc/CPK.cpp` | `ok 0 errors` | `ok 0 errors` |

`tree_sha` **没变**：三条错挂本来就不参与生成（`InitPackFiles` 还有 functions.json 侧定义，`~CPK` 没有 decomp 文件），
所以这次是「注解层纠错、产物零变化」。`CPK.cpp` 与 `/tmp/t_base292/Misc/CPK.cpp` 直接 `diff` 为空。

### 4.5 关于 `probe s2 exited 1`

`codegen all` 尾部的 `probe s2` 返回 1，是 `tools/regression_detector.py` 对**旧基线**的 `(code,msg)` 比对报警，
不是本轮编译失败：同一次运行打印的 `S2 cpp: 168/229 ok | own-fail 61 | imported-only 0` 与纠正前一致，
`data/status/probe_census.json` 的 `generated_at 2026-12-02T18:03:23`、`sum(errors)=501` 也一致。
共用工作树当时还有 #306 的 `hardcode_policies` 在途改动，本卡不引用其读数。

## 5. 复跑命令

```bash
cd /home/peng/workspace/PAL3Decomp

# 1) 注解一致性
python3 pipeline/check_annotations.py 2>&1 | tail -3

# 2) 生成 + 普查
python3 pipeline/cli.py codegen all
python3 - <<'EOF'
import json
c=json.load(open('data/status/probe_census.json'))
s=c['s2']
print(c['generated_at'], s['total'], s['ok'], s['fail_own'], s['fail_imported_only'],
      sum(len(r['errors']) for r in s['results']))
EOF

# 3) 树哈希（排除 _manifest.json）
python3 - <<'EOF'
import hashlib,os
h=hashlib.sha256()
for root,ds,fs in os.walk('pal3/src'):
    ds.sort(); fs.sort()
    for f in fs:
        if f=='_manifest.json': continue
        p=os.path.join(root,f); h.update(p.encode()); h.update(open(p,'rb').read())
print(h.hexdigest())
EOF
```

## 6. 未覆盖 / 后续

- `0x56ADF0`（156B 的 `UIFrameContainer` 派生未命名类）不在本卡：按 #304 结论「先证名」，由 **#307** 统一建模。
- `0x570A04` 本地类的类名也未定：本卡只做**移除错归属**，不新建类、不编名；归 #307。
- `CPK.json` 里 `0x0053C250` 从 methods 删除后，`CPK::InitPackFiles` 的生成来源只剩 `functions.json` 侧；
  本次 `tree_sha` 证明产物未变，若后续要正名/迁移该定义，需另开卡带 IAT/函数体证据。
