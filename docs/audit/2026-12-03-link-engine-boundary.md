# `engine_sdk_boundary` 169 条裁决：真 SDK 边界 / 注解缺出口 / 生成码臆造

**范围**：`data/status/link_unresolved_buckets.json` 的 `engine_sdk_boundary` 全部 169 条（只读）。

## 1. 口径

- `sdk_header_only`：SDK 头有声明（或 `__imp_`/D3DX 外部导入），二进制无 PAL3 实现；属真 SDK 边界。
- `missing_from_annotation`：二进制有 PAL3 实现、注解也有方法，但生成树无 `.cpp` 出口（注解/生成器出口缺失）。
- `phantom`：既无 SDK 声明也无二进制实现，属生成码臆造。
- 二进制实现只认 PAL3 代码区 `0x400000..0x600000`；`__imp_` 视为导入符号，不当作实现。

## 2. 三类计数

| 裁决 | 条数 | 说明 |
|---|---:|---|
| sdk_header_only | 155 | 127 条 `__imp_` + 27 条 gbengine 类方法 + 1 条 D3DX |
| missing_from_annotation | 14 | 全部 `gbBinkVideo` 方法，实现 0x53xxxx/0x52xxxx |
| phantom | 0 | 本桶无生成码臆造 |
| **合计** | **169** | |

## 3. 169 条逐条裁决

| # | symbol | class::method | refs | SDK 头声明 | 二进制实现 | 裁决 |
|---:|---|---|---:|---|---|---|
| 1 | `?GetInstance@gbBinkVideo@@SAPAVCScreenMode@@XZ` | gbBinkVideo::GetInstance | 26 | 无 | 0x0053df70 | missing_from_annotation |
| 2 | `__imp_?Release@gbRefObject@@QAEXXZ` | gbRefObject::Release | 24 | include/gbengine_api.h:991 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 3 | `?AudioSetPosition@gbBinkVideo@@QAEXPBXH@Z` | gbBinkVideo::AudioSetPosition | 20 | 无 | 0x0053e2e0 | missing_from_annotation |
| 4 | `__imp_?GetDynVertBuf@gbVertPoolMgr@@QAEPAVgbDynVertBuf@@I@Z` | gbVertPoolMgr::GetDynVertBuf | 20 | include/gbengine_api.h:89 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 5 | `?Pop@gbMatrixStack@@QAEXXZ` | gbMatrixStack::Pop | 19 | include/topo_api.h:106 | 无 | sdk_header_only |
| 6 | `?Push@gbMatrixStack@@QAEXXZ` | gbMatrixStack::Push | 19 | include/topo_api.h:106 | 无 | sdk_header_only |
| 7 | `__imp_?LoadTexture@gbTexture@@QAEXH@Z` | gbTexture::LoadTexture | 19 | include/gbengine_api.h:246 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 8 | `__imp_??0gbColorQuad@@QAE@XZ` | gbColorQuad::gbColorQuad | 12 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 9 | `__imp_??0gbMatrix4@@QAE@XZ` | gbMatrix4::gbMatrix4 | 12 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 10 | `__imp_?RenderGeomQuad@gbDynVertBuf@@QAEXPAUgbGeomQuad@@HPAVgbRenderEffect@@PAUgbTextureArray@@@Z` | gbDynVertBuf::RenderGeomQuad | 12 | include/gbengine_api.h:467 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 11 | `?Rotate@gbMatrixStack@@QAEXMAAUgbVec3D@@@Z` | gbMatrixStack::Rotate | 11 | include/topo_api.h:106 | 无 | sdk_header_only |
| 12 | `?GetAudioManager@gbBinkVideo@@QAEHXZ` | gbBinkVideo::GetAudioManager | 9 | 无 | 0x0053e500 | missing_from_annotation |
| 13 | `?Translate@gbMatrixStack@@QAEXAAUgbVec3D@@@Z` | gbMatrixStack::Translate | 8 | include/topo_api.h:106 | 无 | sdk_header_only |
| 14 | `__imp_??0gbTextureArray@@QAE@XZ` | gbTextureArray::gbTextureArray | 8 | include/gbengine_api.h:1208 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 15 | `__imp_?NewRenderEffect@gbEffectMgr@@QAEPAVgbRenderEffect@@PBDI@Z` | gbEffectMgr::NewRenderEffect | 8 | include/gbengine_api.h:76 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 16 | `__imp_?RenderUIQuad@gbDynVertBuf@@QAEXPAUgbUIQuad@@HPAVgbRenderEffect@@PAUgbTextureArray@@@Z` | gbDynVertBuf::RenderUIQuad | 8 | include/gbengine_api.h:467 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 17 | `?Scale@gbMatrixStack@@QAEXMMM@Z` | gbMatrixStack::Scale | 7 | include/topo_api.h:106 | 无 | sdk_header_only |
| 18 | `__imp_??4gbVec3D@@QAEXABU0@@Z` | gbVec3D::gbVec3D | 7 | include/topo_api.h:83 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 19 | `__imp_?LoadIdentity@gbMatrix4@@QAEXXZ` | gbMatrix4::LoadIdentity | 7 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 20 | `__imp_?Normalize@gbVec3D@@QAEXXZ` | gbVec3D::Normalize | 7 | include/topo_api.h:83 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 21 | `__imp_?StopSoundStream@gbAudioManager@@QAEXH@Z` | gbAudioManager::StopSoundStream | 7 | include/gbengine_api.h:257 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 22 | `?GetTop@gbMatrixStack@@QAEPAUgbMatrix4@@XZ` | gbMatrixStack::GetTop | 6 | include/topo_api.h:106 | 无 | sdk_header_only |
| 23 | `?Translate@gbMatrixStack@@QAEXMMM@Z` | gbMatrixStack::Translate | 6 | include/topo_api.h:106 | 无 | sdk_header_only |
| 24 | `__imp_??0gbOBBox@@QAE@XZ` | gbOBBox::gbOBBox | 6 | include/gbengine_api.h:880 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 25 | `?Attach@gbVisNode@@UAEHPAVgbRenderEffect@@@Z` | gbVisNode::Attach | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 26 | `?AttachSelf@gbVisNode@@UAEXPAVgbRenderEffect@@@Z` | gbVisNode::AttachSelf | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 27 | `?GetAABBox@gbVisNode@@UAEHPAUgbAABBox@@@Z` | gbVisNode::GetAABBox | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 28 | `?GetBoundSphere@gbVisNode@@UAEXPAUgbSphere@@@Z` | gbVisNode::GetBoundSphere | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 29 | `?Render@gbVisNode@@UAEXPAUgbRenderInfoObj@@@Z` | gbVisNode::Render | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 30 | `?RenderShadowVolume@gbVisNode@@UAEXPAUgbRenderInfoObj@@@Z` | gbVisNode::RenderShadowVolume | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 31 | `?Reset@gbVisNode@@UAEXM@Z` | gbVisNode::Reset | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 32 | `?Update@gbVisNode@@UAEXXZ` | gbVisNode::Update | 5 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 33 | `__imp_??0gbGeomNode@@QAE@XZ` | gbGeomNode::gbGeomNode | 5 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 34 | `__imp_?ColorQuadFmt@gbColorQuad@@2HA` | gbColorQuad::ColorQuadFmt | 5 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 35 | `__imp_?DetachAll3D@gbAudioManager@@QAEXXZ` | gbAudioManager::DetachAll3D | 5 | include/gbengine_api.h:257 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 36 | `__imp_?Length@gbVec3D@@QBEMXZ` | gbVec3D::Length | 5 | include/topo_api.h:83 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 37 | `__imp_?LoadFromFile@gbGeomNode@@QAEHPBD0P6AXHH@Z@Z` | gbGeomNode::LoadFromFile | 5 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 38 | `?Attach@gbGeomNode@@UAEHPAVgbRenderEffect@@@Z` | gbGeomNode::Attach | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 39 | `?AttachSelf@gbGeomNode@@UAEXPAVgbRenderEffect@@@Z` | gbGeomNode::AttachSelf | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 40 | `?EnableShadow@gbGeomNode@@UAEXH@Z` | gbGeomNode::EnableShadow | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 41 | `?GetAABBox@gbGeomNode@@UAEHPAUgbAABBox@@@Z` | gbGeomNode::GetAABBox | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 42 | `?GetBoundSphere@gbGeomNode@@UAEXPAUgbSphere@@@Z` | gbGeomNode::GetBoundSphere | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 43 | `?PlayCPKStream@gbBinkVideo@@QAEHH@Z` | gbBinkVideo::PlayCPKStream | 4 | 无 | 0x0053ea80 | missing_from_annotation |
| 44 | `?Render@gbGeomNode@@UAEXPAUgbRenderInfoObj@@@Z` | gbGeomNode::Render | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 45 | `?RenderShadowVolume@gbGeomNode@@UAEXPAUgbRenderInfoObj@@@Z` | gbGeomNode::RenderShadowVolume | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 46 | `?Reset@gbGeomNode@@UAEXM@Z` | gbGeomNode::Reset | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 47 | `?Update@gbGeomNode@@UAEXXZ` | gbGeomNode::Update | 4 | include/gbengine_api.h:222 | 无 | sdk_header_only |
| 48 | `__imp_??0gbRay@@QAE@XZ` | gbRay::gbRay | 4 | include/gbengine_api.h:795 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 49 | `__imp_??1gbGeomNode@@UAE@XZ` | gbGeomNode::gbGeomNode | 4 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 50 | `__imp_?Begin@gbSceneGraph@@QAEXPAVgbCamera@@@Z` | gbSceneGraph::Begin | 4 | include/gbengine_api.h:86 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 51 | `__imp_?End@gbSceneGraph@@QAEXXZ` | gbSceneGraph::End | 4 | include/gbengine_api.h:86 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 52 | `__imp_?GetOBBox@gbGeomNode@@QAEPAUgbOBBox@@PAU2@@Z` | gbGeomNode::GetOBBox | 4 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 53 | `__imp_?Read@gbVFileSystem@@QAEXPAXIPAVgbVFile@@@Z` | gbVFileSystem::Read | 4 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 54 | `__imp_?SetDimention@gbCamera@@QAEXHH@Z` | gbCamera::SetDimention | 4 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 55 | `?AudioFadeOut@gbBinkVideo@@QAEXXZ` | gbBinkVideo::AudioFadeOut | 3 | 无 | 0x0053ea60 | missing_from_annotation |
| 56 | `?AudioStopAll@gbBinkVideo@@QAEXXZ` | gbBinkVideo::AudioStopAll | 3 | 无 | 0x0053e950 | missing_from_annotation |
| 57 | `?EnableShadow@gbVisNode@@UAEXH@Z` | gbVisNode::EnableShadow | 3 | include/gbengine_api.h:290 | 无 | sdk_header_only |
| 58 | `?InitSceneAudio@gbBinkVideo@@QAEHH@Z` | gbBinkVideo::InitSceneAudio | 3 | 无 | 0x00527f50 | missing_from_annotation |
| 59 | `?LoadIdentity@gbMatrixStack@@QAEXXZ` | gbMatrixStack::LoadIdentity | 3 | include/topo_api.h:106 | 无 | sdk_header_only |
| 60 | `?LoadMatrix@gbMatrixStack@@QAEXPAUgbMatrix4@@@Z` | gbMatrixStack::LoadMatrix | 3 | include/topo_api.h:106 | 无 | sdk_header_only |
| 61 | `__imp_??0gbCamera@@QAE@PAVgbGfxManager@@@Z` | gbCamera::gbCamera | 3 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 62 | `__imp_??0gbTextureArray@@QAE@PAVgbTexture@@@Z` | gbTextureArray::gbTextureArray | 3 | include/gbengine_api.h:1208 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 63 | `__imp_?GetTotalOBBox@gbGeomNode@@QAEPAUgbOBBox@@PAU2@@Z` | gbGeomNode::GetTotalOBBox | 3 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 64 | `__imp_?RightTranslate@gbMatrix4@@QAEXAAUgbVec3D@@@Z` | gbMatrix4::RightTranslate | 3 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 65 | `__imp_?SetAsCurrent@gbCamera@@QAEXH@Z` | gbCamera::SetAsCurrent | 3 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 66 | `__imp_?SetLookAt@gbCamera@@QAEXPAUgbVec3D@@00@Z` | gbCamera::SetLookAt | 3 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 67 | `__imp_?Transform@gbMatrix4@@QBEXPAUgbVec3D@@H@Z` | gbMatrix4::Transform | 3 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 68 | `__imp_?gbCrc32Compute@@YAIPBD@Z` | gbCrc32Compute | 3 | include/gbengine/gbMisc.h:48 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 69 | `__imp_??0gbColorQuad@@QAE@EEEE@Z` | gbColorQuad::gbColorQuad | 2 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 70 | `__imp_??0gbVec3D@@QAE@MMM@Z` | gbVec3D::gbVec3D | 2 | include/topo_api.h:83 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 71 | `__imp_??0gbVisNode@@QAE@XZ` | gbVisNode::gbVisNode | 2 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 72 | `__imp_??1gbVisNode@@UAE@XZ` | gbVisNode::gbVisNode | 2 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 73 | `__imp_?Apply@gbRenderEffect@@QAEXXZ` | gbRenderEffect::Apply | 2 | include/gbengine_api.h:192 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 74 | `__imp_?CloseFile@gbVFileSystem@@QAEXPAVgbVFile@@@Z` | gbVFileSystem::CloseFile | 2 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 75 | `__imp_?GetAABBox@gbOBBox@@QAEXAAUgbAABBox@@@Z` | gbOBBox::GetAABBox | 2 | include/gbengine_api.h:880 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 76 | `__imp_?GetMatrix@gbQuaternion@@QBEXPAUgbMatrix4@@@Z` | gbQuaternion::GetMatrix | 2 | include/topo_api.h:58 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 77 | `__imp_?IdentityWorldMatrix@gbGfxManager@@QAEXXZ` | gbGfxManager::IdentityWorldMatrix | 2 | include/gbengine_api.h:18 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 78 | `__imp_?IntersectPlane@gbRay@@QAEMAAUgbVec3D@@0@Z` | gbRay::IntersectPlane | 2 | include/gbengine_api.h:795 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 79 | `__imp_?IsColOBB@gbRay@@QAEHAAUgbOBBox@@@Z` | gbRay::IsColOBB | 2 | include/gbengine_api.h:795 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 80 | `__imp_?LoadImageFile@gbImage2D@@QAEHPADH@Z` | gbImage2D::LoadImageFile | 2 | include/gbengine_api.h:489 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 81 | `__imp_?NewOneRenderObj@gbSceneGraph@@QAEPAUgbRenderInfoObj@@PAVgbVisNode@@@Z` | gbSceneGraph::NewOneRenderObj | 2 | include/gbengine_api.h:86 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 82 | `__imp_?NewTrivalEffect@gbEffectMgr@@QAEPAVgbRenderEffect@@H@Z` | gbEffectMgr::NewTrivalEffect | 2 | include/gbengine_api.h:76 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 83 | `__imp_?OpenFile@gbVFileSystem@@QAEPAVgbVFile@@PBDI@Z` | gbVFileSystem::OpenFile | 2 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 84 | `__imp_?PointWorldToScr@gbCamera@@QAEXPAUgbVec3D@@AAM1@Z` | gbCamera::PointWorldToScr | 2 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 85 | `__imp_?Release@gbImage2D@@QAEXXZ` | gbImage2D::Release | 2 | include/gbengine_api.h:489 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 86 | `__imp_?ReplaceTexture@gbGeomNode@@QAEXPBD@Z` | gbGeomNode::ReplaceTexture | 2 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 87 | `__imp_?Rotate@gbMatrix4@@QBEXPBUgbVec3D@@PAU2@@Z` | gbMatrix4::Rotate | 2 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 88 | `__imp_?SetAxisAngle@gbMatrix4@@QAEXPAUgbVec3D@@M@Z` | gbMatrix4::SetAxisAngle | 2 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 89 | `__imp_?SetTexture@gbGfxManager_D3D@@QAEXPAUgbTextureArray@@@Z` | gbGfxManager_D3D::SetTexture | 2 | include/gbengine_api.h:1372 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 90 | `__imp_?Transform@gbMatrix4@@QBEXPBUgbVec3D@@PAU2@@Z` | gbMatrix4::Transform | 2 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 91 | `__imp_?pSceneGraph@gbVisNode@@2PAVgbSceneGraph@@A` | gbVisNode::pSceneGraph | 2 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 92 | `?CreateDevice@gbBinkVideo@@QAEHHHHH@Z` | gbBinkVideo::CreateDevice | 1 | 无 | 0x0053c440 | missing_from_annotation |
| 93 | `?InitPlayerData@gbBinkVideo@@QAEDXZ` | gbBinkVideo::InitPlayerData | 1 | 无 | 0x0052d230 | missing_from_annotation |
| 94 | `?Method@gbBinkVideo@@QAEPAKPAK@Z` | gbBinkVideo::Method | 1 | 无 | 0x0053f4c0 | missing_from_annotation |
| 95 | `?PlaySoundStream@gbBinkVideo@@QAEHPBX@Z` | gbBinkVideo::PlaySoundStream | 1 | 无 | 0x0053dfb0 | missing_from_annotation |
| 96 | `?PlayVideo@gbBinkVideo@@QAEHH@Z` | gbBinkVideo::PlayVideo | 1 | 无 | 0x0053c5a0 | missing_from_annotation |
| 97 | `?SetViewport@gbBinkVideo@@QAEHHH@Z` | gbBinkVideo::SetViewport | 1 | 无 | 0x0053c6f0 | missing_from_annotation |
| 98 | `?UpdateRenderState@gbBinkVideo@@QAEDPAH@Z` | gbBinkVideo::UpdateRenderState | 1 | 无 | 0x0053f220 | missing_from_annotation |
| 99 | `_D3DXVec3Normalize@8` | — | 1 | 无（D3DX9 SDK，仓库未 vendored） | 无 | sdk_header_only |
| 100 | `__imp_??0CIniFile@@QAE@XZ` | CIniFile::CIniFile | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 101 | `__imp_??0CPK@@QAE@XZ` | CPK::CPK | 1 | include/gbengine_api.h:152 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 102 | `__imp_??0gbColorQuad@@QAE@AAU0@@Z` | gbColorQuad::gbColorQuad | 1 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 103 | `__imp_??0gbColorQuad@@QAE@K@Z` | gbColorQuad::gbColorQuad | 1 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 104 | `__imp_??0gbImage2D@@QAE@XZ` | gbImage2D::gbImage2D | 1 | include/gbengine_api.h:489 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 105 | `__imp_??0gbParticleEffect@@QAE@XZ` | gbParticleEffect::gbParticleEffect | 1 | include/gbengine_api.h:554 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 106 | `__imp_??0gbVFileSystem@@QAE@XZ` | gbVFileSystem::gbVFileSystem | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 107 | `__imp_??0gbVolModNode@@QAE@XZ` | gbVolModNode::gbVolModNode | 1 | include/gbengine_api.h:698 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 108 | `__imp_??1CIniFile@@QAE@XZ` | CIniFile::CIniFile | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 109 | `__imp_??1gbImage2D@@QAE@XZ` | gbImage2D::gbImage2D | 1 | include/gbengine_api.h:489 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 110 | `__imp_??1gbParticleEffect@@UAE@XZ` | gbParticleEffect::gbParticleEffect | 1 | include/gbengine_api.h:554 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 111 | `__imp_??1gbSound3DNode@@QAE@XZ` | gbSound3DNode::gbSound3DNode | 1 | include/gbengine_api.h:263 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 112 | `__imp_??1gbVFileSystem@@QAE@XZ` | gbVFileSystem::gbVFileSystem | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 113 | `__imp_??1gbVolModNode@@UAE@XZ` | gbVolModNode::gbVolModNode | 1 | include/gbengine_api.h:698 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 114 | `__imp_??1gbVolumeModifier@@UAE@XZ` | gbVolumeModifier::gbVolumeModifier | 1 | include/gbengine_api.h:973 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 115 | `__imp_??4gbColorQuad@@QAEAAU0@ABU0@@Z` | gbColorQuad::gbColorQuad | 1 | include/gbengine_api.h:1178 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 116 | `__imp_??4gbMatrix4@@QAEXABU0@@Z` | gbMatrix4::gbMatrix4 | 1 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 117 | `__imp_??_7gbLightObj@@6B@` | gbLightObj::gbLightObj | 1 | include/gbengine_api.h:763 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 118 | `__imp_?Attach@gbVolModNode@@UAEHPAVgbRenderEffect@@@Z` | gbVolModNode::Attach | 1 | include/gbengine_api.h:698 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 119 | `__imp_?Begin@gbRenderEffect@@QAEHXZ` | gbRenderEffect::Begin | 1 | include/gbengine_api.h:192 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 120 | `__imp_?EnableShadow@gbVisNode@@UAEXH@Z` | gbVisNode::EnableShadow | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 121 | `__imp_?End@gbRenderEffect@@QAEXXZ` | gbRenderEffect::End | 1 | include/gbengine_api.h:192 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 122 | `__imp_?GetAABBox@gbVisNode@@UAEHPAUgbAABBox@@@Z` | gbVisNode::GetAABBox | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 123 | `__imp_?GetBlend@gbVisNode@@QAE?AW4NodeBlend@@AAM@Z` | gbVisNode::GetBlend | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 124 | `__imp_?GetEmitter@gbParticleEffect@@QAEPAVgbPartEmitter@@H@Z` | gbParticleEffect::GetEmitter | 1 | include/gbengine_api.h:554 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 125 | `__imp_?GetFileSize@gbVFileSystem@@QAEJPAVgbVFile@@@Z` | gbVFileSystem::GetFileSize | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 126 | `__imp_?GetParticleGroup@gbParticleEffect@@QAEPAVgbParticleGroup@@H@Z` | gbParticleEffect::GetParticleGroup | 1 | include/gbengine_api.h:554 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 127 | `__imp_?GetRayToScreen@gbCamera@@QAEXMMPAUgbRay@@@Z` | gbCamera::GetRayToScreen | 1 | include/gbengine_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 128 | `__imp_?GetViewMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ` | gbGfxManager::GetViewMatrix | 1 | include/gbengine_api.h:18 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 129 | `__imp_?GetWorldMatrix@gbGfxManager@@QAEPBUgbMatrix4@@XZ` | gbGfxManager::GetWorldMatrix | 1 | include/gbengine_api.h:18 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 130 | `__imp_?Init@gbLightObj@@QAEXW4LIGHT_TYPE@@@Z` | gbLightObj::Init | 1 | include/gbengine_api.h:763 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 131 | `__imp_?Init@gbVFileSystem@@QAEHPAD@Z` | gbVFileSystem::Init | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 132 | `__imp_?IsColOBB@gbOBBox@@QAEHPAU1@@Z` | gbOBBox::IsColOBB | 1 | include/gbengine_api.h:880 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 133 | `__imp_?IsColOBB_H@gbRay@@QAEHAAUgbOBBox@@@Z` | gbRay::IsColOBB_H | 1 | include/gbengine_api.h:795 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 134 | `__imp_?LoadFromFile@gbParticleEffect@@QAEHPAD@Z` | gbParticleEffect::LoadFromFile | 1 | include/gbengine_api.h:554 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 135 | `__imp_?LoadFromFile@gbSound2DNode@@QAEHPAD@Z` | gbSound2DNode::LoadFromFile | 1 | include/gbengine_api.h:262 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 136 | `__imp_?MultiplyBy@gbQuaternion@@QAEXPAU1@0@Z` | gbQuaternion::MultiplyBy | 1 | include/topo_api.h:58 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 137 | `__imp_?OpenFileRead@CIniFile@@QAEHPBD@Z` | CIniFile::OpenFileRead | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 138 | `__imp_?Pass@gbRenderEffect@@QAEXH@Z` | gbRenderEffect::Pass | 1 | include/gbengine_api.h:192 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 139 | `__imp_?Play@gbSound2DNode@@QAEXXZ` | gbSound2DNode::Play | 1 | include/gbengine_api.h:262 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 140 | `__imp_?PopMessage@gbVisNode@@QAEHAAUgbNodeMsgObj@@@Z` | gbVisNode::PopMessage | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 141 | `__imp_?ReadLine@CIniFile@@QAEHPBDPAH@Z` | CIniFile::ReadLine | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 142 | `__imp_?ReadLine@CIniFile@@QAEHPBDPAM@Z` | CIniFile::ReadLine | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 143 | `__imp_?ReadSection@CIniFile@@QAEHPAD@Z` | CIniFile::ReadSection | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 144 | `__imp_?ReadStart@CIniFile@@QAEXXZ` | CIniFile::ReadStart | 1 | include/gbengine_api.h:322 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 145 | `__imp_?Release@gbVFileSystem@@QAEXXZ` | gbVFileSystem::Release | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 146 | `__imp_?RenderGeomQuadViaStrip@gbDynVertBuf@@QAEXPAUgbGeomQuad@@HPAVgbRenderEffect@@PAUgbTextureArray@@K@Z` | gbDynVertBuf::RenderGeomQuadViaStrip | 1 | include/gbengine_api.h:467 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 147 | `__imp_?RenderLineStrip@gbDynVertBuf@@QAEXUgbColorQuad@@PAUgbVec3D@@HPAVgbRenderEffect@@@Z` | gbDynVertBuf::RenderLineStrip | 1 | include/gbengine_api.h:467 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 148 | `__imp_?ReplaceTexture@gbGeomNode@@QAEXPAVgbTexture@@@Z` | gbGeomNode::ReplaceTexture | 1 | include/gbengine_api.h:222 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 149 | `__imp_?RightMultiply@gbMatrix4@@QAEXABU1@@Z` | gbMatrix4::RightMultiply | 1 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 150 | `__imp_?RotateIn@gbMatrix4@@QAEXPAUgbVec3D@@@Z` | gbMatrix4::RotateIn | 1 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 151 | `__imp_?Seek@gbVFileSystem@@QAEXPAVgbVFile@@JH@Z` | gbVFileSystem::Seek | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 152 | `__imp_?SetAxisAngle@gbMatrix4@@QAEXW4gbAxis@@M@Z` | gbMatrix4::SetAxisAngle | 1 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 153 | `__imp_?SetAxisAngle@gbQuaternion@@QAEXPAUgbVec3D@@M@Z` | gbQuaternion::SetAxisAngle | 1 | include/topo_api.h:58 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 154 | `__imp_?SetBlend@gbVisNode@@QAEXW4NodeBlend@@M@Z` | gbVisNode::SetBlend | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 155 | `__imp_?SetListenerOrientation@gbAudioManager@@QAEXAAUgbVec3D@@0@Z` | gbAudioManager::SetListenerOrientation | 1 | include/gbengine_api.h:257 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 156 | `__imp_?SetListenerPosition@gbAudioManager@@QAEXABUgbVec3D@@@Z` | gbAudioManager::SetListenerPosition | 1 | include/gbengine_api.h:257 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 157 | `__imp_?SetLoopEmit@gbPartEmitter@@QAEX_N@Z` | gbPartEmitter::SetLoopEmit | 1 | include/gbengine_api.h:561 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 158 | `__imp_?SetMusicMasterVolume@gbAudioManager@@QAEXM@Z` | gbAudioManager::SetMusicMasterVolume | 1 | include/gbengine_api.h:257 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 159 | `__imp_?SetTimeScale@gbVisNode@@QAEXM@Z` | gbVisNode::SetTimeScale | 1 | include/gbengine_api.h:290 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 160 | `__imp_?SetVariant@gbRenderEffect@@QAEXW4GBPARAMHANDLE@@PAX@Z` | gbRenderEffect::SetVariant | 1 | include/gbengine_api.h:192 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 161 | `__imp_?SetVolModObj@gbVolModNode@@QAEXPAVgbVolumeModifier@@@Z` | gbVolModNode::SetVolModObj | 1 | include/gbengine_api.h:698 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 162 | `__imp_?SetYawPitchRoll@gbQuaternion@@QAEXMMM@Z` | gbQuaternion::SetYawPitchRoll | 1 | include/topo_api.h:58 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 163 | `__imp_?Stop@gbSound2DNode@@QAEXXZ` | gbSound2DNode::Stop | 1 | include/gbengine_api.h:262 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 164 | `__imp_?Transform@gbMatrix4@@QBEXPAUgbVec3D@@0H@Z` | gbMatrix4::Transform | 1 | include/topo_api.h:16 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 165 | `__imp_?UpdateTexture@gbTexture@@QAEXPAVgbImage2D@@@Z` | gbTexture::UpdateTexture | 1 | include/gbengine_api.h:246 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 166 | `__imp_?Write@gbVFileSystem@@QAEXPAXIPAVgbVFile@@@Z` | gbVFileSystem::Write | 1 | include/gbengine_api.h:420 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 167 | `__imp_?WriteJpegImage@gbImage2D@@QAEXPADH@Z` | gbImage2D::WriteJpegImage | 1 | include/gbengine_api.h:489 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 168 | `__imp_?g_CurrentTime@@3NA` | g_CurrentTime | 1 | include/pal3_globals.h:66 | 无（__imp_ 导入符号未链接） | sdk_header_only |
| 169 | `__imp_?gbUpdateCurTime@@YANXZ` | gbUpdateCurTime | 1 | include/gbengine/gbMisc.h:69 | 无（__imp_ 导入符号未链接） | sdk_header_only |

## 4. `missing_from_annotation` 前 10 派单建议

14 条全是 `gbBinkVideo`；注解 `data/annotations/structs/gbBinkVideo.json` 已有 57 个方法、二进制实现均在 0x52/0x53 段，但生成树没有 `pal3/src/Misc/gbBinkVideo.cpp`。因此不是“补成员注解”，而是补发射出口。

| # | symbol | refs | 实现 | 建议 |
|---:|---|---:|---|---|
| 1 | `gbBinkVideo::GetInstance` | 26 | 0x0053df70 | #1 生成器域/发射出口：gbBinkVideo::GetInstance（refs 26，实现 0x0053df70）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 2 | `gbBinkVideo::AudioSetPosition` | 20 | 0x0053e2e0 | #2 生成器域/发射出口：gbBinkVideo::AudioSetPosition（refs 20，实现 0x0053e2e0）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 3 | `gbBinkVideo::GetAudioManager` | 9 | 0x0053e500 | #3 生成器域/发射出口：gbBinkVideo::GetAudioManager（refs 9，实现 0x0053e500）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 4 | `gbBinkVideo::PlayCPKStream` | 4 | 0x0053ea80 | #4 生成器域/发射出口：gbBinkVideo::PlayCPKStream（refs 4，实现 0x0053ea80）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 5 | `gbBinkVideo::AudioFadeOut` | 3 | 0x0053ea60 | #5 生成器域/发射出口：gbBinkVideo::AudioFadeOut（refs 3，实现 0x0053ea60）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 6 | `gbBinkVideo::AudioStopAll` | 3 | 0x0053e950 | #6 生成器域/发射出口：gbBinkVideo::AudioStopAll（refs 3，实现 0x0053e950）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 7 | `gbBinkVideo::InitSceneAudio` | 3 | 0x00527f50 | #7 生成器域/发射出口：gbBinkVideo::InitSceneAudio（refs 3，实现 0x00527f50）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 8 | `gbBinkVideo::CreateDevice` | 1 | 0x0053c440 | #8 生成器域/发射出口：gbBinkVideo::CreateDevice（refs 1，实现 0x0053c440）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 9 | `gbBinkVideo::InitPlayerData` | 1 | 0x0052d230 | #9 生成器域/发射出口：gbBinkVideo::InitPlayerData（refs 1，实现 0x0052d230）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |
| 10 | `gbBinkVideo::Method` | 1 | 0x0053f4c0 | #10 生成器域/发射出口：gbBinkVideo::Method（refs 1，实现 0x0053f4c0）注解已有方法但无 .cpp；排查 pipeline/gen/data.py 类域排除与发射清单，禁止重复补同名 methods。 |

## 5. `phantom`

本桶 `phantom = 0`。没有出现“SDK 头无声明、二进制无实现”的符号；`_D3DXVec3Normalize@8` 是 D3DX9 外部导入（仓库未 vendored 头），归 SDK 边界；`__imp_??_7gbLightObj@@6B@` 是引擎导入 vtable，头声明见 `include/gbengine_api.h:763`。

## 6. SDK 侧分类摘要

| 类/组 | 条数 | 头位置示例 |
|---|---:|---|
| gbVisNode | 18 | include/gbengine_api.h:290 |
| gbGeomNode | 16 | include/gbengine_api.h:222 |
| gbMatrix4 | 12 | include/topo_api.h:16 |
| gbVFileSystem | 10 | include/gbengine_api.h:420 |
| gbMatrixStack | 9 | include/topo_api.h:106 |
| CIniFile | 7 | include/gbengine_api.h:322 |
| gbColorQuad | 6 | include/gbengine_api.h:1178 |
| gbCamera | 6 | include/gbengine_api.h:16 |
| gbAudioManager | 5 | include/gbengine_api.h:257 |
| gbRenderEffect | 5 | include/gbengine_api.h:192 |
| gbImage2D | 5 | include/gbengine_api.h:489 |
| gbParticleEffect | 5 | include/gbengine_api.h:554 |
| gbDynVertBuf | 4 | include/gbengine_api.h:467 |
| gbVec3D | 4 | include/topo_api.h:83 |
| gbRay | 4 | include/gbengine_api.h:795 |
| (global/imp) | 4 | include/gbengine/gbMisc.h:48 |
| gbQuaternion | 4 | include/topo_api.h:58 |
| gbVolModNode | 4 | include/gbengine_api.h:698 |
| gbOBBox | 3 | include/gbengine_api.h:880 |
| gbSceneGraph | 3 | include/gbengine_api.h:86 |

## 7. 复跑命令

```bash
python3 - <<'PY'
import json,collections
b=json.load(open('data/status/link_unresolved_buckets.json'))['buckets']['engine_sdk_boundary']
print(len(b))  # 169
t=json.load(open('data/status/link_engine_boundary_triage.json'))
print(t['meta']['counts'], len(t['symbols']))
PY
```

## 8. 边界

- 只读：未改注解/生成器，未跑 codegen/match。
- 头声明按 `include/**/*.h` 文本扫描；D3DX 头不在仓库，已在表中标“无（D3DX9 SDK，仓库未 vendored）”。
- `gbBinkVideo` 的出口缺失根因在生成器类域/发射清单，不在成员注解；本卡只给裁决与派单，不落地。
