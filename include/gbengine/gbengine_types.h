#pragma once

#include <windows.h>
#include <d3d9.h>
#include "gbengine/gbengine_export.h"

// Forward declarations (pointer-only usage, no header available without circular deps)
class gbGfxManager;
class gbTexture;

enum gbAxis {
    GB_AXIS_X = 0,
    GB_AXIS_Y = 1,
    GB_AXIS_Z = 2
};

// Basic math types
struct gbVec2D {
    float x, y;
};

struct gbVec3D {
    float x, y, z;

    // Methods (auto-generated)
    // F70（第 127 轮）：GBAPI 按成员给 —— 只给 IAT 实测存在的 9 个成员 
    // （ctor×2 / operator= / operator*= / operator+= / CrossProduct / DotProduct / Length / Normalize）。 
    // 类级 GBAPI 对"引擎导出 + 游戏侧又实现"的类是错的：`Copy(int, gbVec3D*)` 由 **PAL3.exe 实现**
    // （0x0042FD40 在 PAL3 的 .text 里）⇒ 类级 dllimport 下补声明会 C2491，且调用点拿不到该重载 
    // （实测 `C2661 'Copy' : no overloaded function takes 2 parameters` **×47**，是本族最大单条）。 
    // 2026-09-26 字节对照（Scene::Render2 reloc 表）：dllimport 默认构造 `??0gbVec3D@@QAE@XZ`
    // 在 PAL3.exe 导入串中 **0 次出现** ⇒ 原始代码从未调用过 ⇒ 不能声明为 dllimport
    // （每个局部 gbVec3D 都会插 lea+call[__imp_] 构造调用）。但又不能完全不声明—— 
    // 三参构造仍在，类非 POD，局部声明 C2512。折衷 = 内联空构造：VC6 对空内联构造 
    // 零代码发射，局部声明处与无构造字节等价。 
    gbVec3D() {}
    GBAPI gbVec3D(float p0, float p1, float p2);
    GBAPI void operator=(struct gbVec3D const & p0);
    bool operator==(struct gbVec3D const & p0);
    struct gbVec3D operator-() const;
    GBAPI void operator*=(float p0);
    GBAPI void operator+=(struct gbVec3D const & p0);
    void operator-=(struct gbVec3D const & p0);
    void operator/=(float p0);
    GBAPI void CrossProduct(struct gbVec3D const * p0, struct gbVec3D * p1) const;
    GBAPI float DotProduct(struct gbVec3D const * p0) const;
    void Inverse();
    int IsNormal();
    bool IsValid() const;
    GBAPI float Length() const;
    float LengthSquare() const;
    GBAPI void Normalize();
    inline void Copy(const gbVec3D& src) { x = src.x; y = src.y; z = src.z; }
    inline void Copy(const gbVec3D* src) { x = src->x; y = src->y; z = src->z; }
    // PAL3.exe 侧实现（decomp/注解 A 级）：`gbVec3D *__thiscall gbVec3D::Copy(int, gbVec3D*)` @0x0042FD40
    // —— 47 条 C2661 的根：调用点就是两参形式（`gbVec3D::Copy(nSrcIndex, pSrc)`）。 
    gbVec3D * Copy(int nSrcIndex, gbVec3D *pSrc);
#ifdef GBVEC3D_NO_CTOR
    inline void Zero() { z = 0.0f; y = 0.0f; x = 0.0f; }
#else
    void Zero();
#endif
// GBVEC3D_NO_CTOR 闸门已无意义（默认构造已删），仅为兼容保留 #else 分支
};

struct gbVec4D {
    float x, y, z, w;
};

/* [batch-link-imp] GBAPI per-member (F70 pattern, same as gbVec3D): the class-level
   dllimport made MSVC6 emit __imp_??0gbColorQuad@@QAE@K@Z for the inline unsigned long
   ctor (UIFrameWnd.cpp cast `(gbColorQuad)p_m_fontcolor->Color`) — a symbol gbengine.dll
   does NOT export (gbengine.def exports only @AAU0@@Z/@EEE@Z/@EEEE@@Z/@XZ). Only the
   DLL-defined members are imported; inline ctor/assign/conversion stay local inline. */
struct gbColorQuad {
    union {
        struct {
            unsigned char Blue, Green, Red, Alpha;
        };
        unsigned int Color;  // Entire color as DWORD
    };

    // Methods (auto-generated)
    GBAPI gbColorQuad(struct gbColorQuad & p0);
    GBAPI gbColorQuad(unsigned char p0, unsigned char p1, unsigned char p2);
    GBAPI gbColorQuad(unsigned char p0, unsigned char p1, unsigned char p2, unsigned char p3);
    GBAPI gbColorQuad();
    gbColorQuad(unsigned long color) { *(unsigned long*)this = color; }
    GBAPI struct gbColorQuad & operator=(struct gbColorQuad const & p0);
    struct gbColorQuad & operator=(unsigned long color) { *(unsigned long*)this = color; return *this; }
    operator unsigned long() const { return *(unsigned long*)this; }
    static GBAPI int ColorQuadFmt;   // gbengine.dll import (IAT 0x0056A558)
};

struct gbColorFlt {
    float Red, Green, Blue, Alpha;

    // Methods (auto-generated)
    struct gbColorFlt & operator=(struct gbColorFlt const & p0);
    int operator!=(struct gbColorFlt & p0);
    void operator+=(struct gbColorFlt const & p0);
};

struct GBAPI gbMatrix4 {
    union {
        struct {
            float xx, xy, xz, xw;
            float yx, yy, yz, yw;
            float zx, zy, zz, zw;
            float tx, ty, tz, tw;
        };
        float m[4][4];
    };

    // Methods (auto-generated)
    gbMatrix4();
    void operator=(struct gbMatrix4 const & p0);
    float operator()(int p0, int p1);
    void operator*=(struct gbMatrix4 const & p0);
    void operator*=(struct gbQuaternion const & p0);
    void operator*=(float const * p0);
    struct gbVec3D * GetColumn(struct gbVec3D * p0, int p1) const;
    struct gbVec4D * GetColumn(struct gbVec4D * p0, int p1) const;
    struct gbVec3D * GetRow(struct gbVec3D * p0, int p1) const;
    struct gbVec4D * GetRow(struct gbVec4D * p0, int p1) const;
    void Invert();
    void Invert(struct gbMatrix4 * p0) const;
    bool IsIdentity() const;
    bool IsOrthonormal() const;
    bool IsValid() const;
    void LeftMultiply(struct gbMatrix4 const & p0);
    void LeftMultiply(struct gbQuaternion const & p0);
    void LeftScale(float p0, float p1, float p2);
    void LeftTranslate(struct gbVec3D & p0);
    void LeftTranslate(float p0, float p1, float p2);
    void LoadIdentity();
    void MakeMatrix(struct gbVec3D & p0, struct gbVec3D & p1, struct gbVec3D & p2);
    void RightMultiply(struct gbMatrix4 const & p0);
    void RightMultiply(struct gbQuaternion const & p0);
    void RightScale(float p0, float p1, float p2);
    void RightTranslate(struct gbVec3D & p0);
    void RightTranslate(float p0, float p1, float p2);
    void Rotate(struct gbVec3D const * p0, struct gbVec3D * p1) const;
    void RotateIn(struct gbVec3D * p0);
    void SetAxisAngle(struct gbVec3D * p0, float p1);
    void SetAxisAngle(enum gbAxis p0, float p1);
    void SetAxisAngle(enum gbAxis p0, float p1, float p2);
    void Transform(struct gbVec3D * p0, struct gbVec3D * p1, int p2) const;
    void Transform(struct gbVec3D * p0, int p1) const;
    void Transform(struct gbVec3D const * p0, struct gbVec3D * p1) const;
    void TransformPlane(float * const p0);
    void Transform_W(struct gbVec3D * p0, struct gbVec3D * p1, int p2) const;
    void Transpose();
    void Transpose(struct gbMatrix4 * p0) const;
};

struct gbRotMatrix {
    float m[3][3];

    // Methods (auto-generated)
    void operator=(struct gbRotMatrix & p0);
    void operator*=(struct gbRotMatrix & p0);
    bool const IsOrthonormal();
    bool const IsValid();
    void LoadIdentity();
    void Rotate(struct gbVec3D * p0, struct gbVec3D * p1);
};

struct GBAPI gbQuaternion {
    float x, y, z, w;

    // Methods (auto-generated)
    struct gbQuaternion & operator=(struct gbQuaternion const & p0);
    void GetAxisAngle(struct gbVec3D * p0, float * p1);
    void GetMatrix(struct gbMatrix4 * p0) const;
    void GetVec3D(float * p0, struct gbVec3D * p1);
    void Inverse();
    int IsNormal();
    bool const IsUnit() const;
    bool const IsValid() const;
    float const Magnitude();
    void MultiplyBy(struct gbQuaternion * p0, struct gbQuaternion * p1);
    float Normalize();
    void RotateVector(struct gbVec3D * p0, struct gbVec3D * p1);
    void SetAxisAngle(struct gbVec3D * p0, float p1);
    void SetMatrix(struct gbMatrix4 * p0);
    void SetTwoVector(struct gbVec3D * p0, struct gbVec3D * p1);
    void SetUnit();
    void SetVec3D(float p0, struct gbVec3D * p1);
    void SetYawPitchRoll(float p0, float p1, float p2);
    void Slerp(struct gbQuaternion * p0, struct gbQuaternion * p1, float p2);
};

struct GBAPI gbRay {
    gbVec3D Origin;
    gbVec3D Direction;

    // Methods (auto-generated)
    struct gbRay & operator=(struct gbRay const & p0);
    float IntersectPlane(struct gbVec3D & p0, struct gbVec3D & p1);
    int IsColAABB(struct gbAABBox & p0);
    int IsColOBB(struct gbOBBox & p0);
    int IsColOBB_H(struct gbOBBox & p0);
    int IsColQuad(struct gbVec3D & p0, struct gbVec3D & p1, struct gbVec3D & p2);
    int IsColSphere(struct gbSphere & p0);
    int IsColTriangle(struct gbVec3D & p0, struct gbVec3D & p1, struct gbVec3D & p2, struct gbVec3D & p3);
    int IsColTriangle(struct gbVec3D & p0, struct gbVec3D & p1, struct gbVec3D & p2);
};

struct GBAPI gbAABBox {
    gbVec3D min;  // [治理 2026-11-10] vMin→min 对齐 ida_structs 权威名(pal3/src 零 vMin/vMax 引用,零影响面)
    gbVec3D max;  // 同上

    // Methods (auto-generated)
    gbAABBox();
    struct gbAABBox & operator=(struct gbAABBox const & p0);
    int IsColAABB(struct gbAABBox & p0);
    int IsColPoint(struct gbVec3D & p0);
    void Transform(struct gbMatrix4 * p0);
};

struct gbOBBox {
    gbMatrix4 trans;
    float xlen, ylen, zlen;

    // Methods (auto-generated)
    GBAPI gbOBBox();
    GBAPI struct gbOBBox & operator=(struct gbOBBox const & p0);
    GBAPI void GetAABBox(struct gbAABBox & p0);
    GBAPI struct gbVec3D GetCenter() const;
    GBAPI float GetRadius() const;
    GBAPI float GetRadiusInDirection(struct gbVec3D const & p0) const;
    GBAPI void GetSphere(struct gbSphere & p0);
    GBAPI int IsColOBB(struct gbOBBox * p0);
    GBAPI int IsColPoint(struct gbVec3D & p0);
    /* [L-VAR 2026-11-11] GetBBox decl add: decomp gbOBBox::GetBBox(0x52F6C0),
       non-exported internal method (absent from def lib). Signature from decomp
       text (OBBox alias normalized to gbOBBox by L-TYPEALIAS). [DBCS-safe: ASCII
       line endings -- GBK lead-byte at EOL would swallow the newline and splice
       the NEXT line into the comment, silently deleting this declaration.] */
    gbOBBox * GetBBox();
};

struct gbSphere {
    float radius;
    gbVec3D center;

    // Methods (auto-generated)
    struct gbSphere & operator=(struct gbSphere const & p0);
    int IsColPoint(struct gbVec3D & p0);
    int IsColSphere(struct gbVec3D & p0, float p1);
    int IsColTriangle(struct gbVec3D & p0, struct gbVec3D & p1, struct gbVec3D & p2);
};

struct gbPlane {
    gbVec3D normal;
    float d;

    // Methods (auto-generated)
    struct gbPlane & operator=(struct gbPlane const & p0);
    int IsColAABB(struct gbAABBox & p0);
    int IsColOBB(struct gbOBBox & p0);
};

class gbUIRect {
public:
    gbTexture* m_pTexture;  // +0x00
    gbGfxManager* m_pGfx;  // +0x04
    float left;             // +0x08
    float top;              // +0x0C
    float width;            // +0x10
    float height;           // +0x14

    // Methods (auto-generated)
    gbUIRect & operator=(gbUIRect const & p0);
    void Init(char * p0, float p1, float p2, float p3, float p4, class gbGfxManager * p5);
    void Release();
    void Render(int p0);
};

enum gbPixelFmtType {
    GB_PFT_UNKNOWN = 0,
    GB_PFT_R8G8B8 = 1,
    GB_PFT_A8R8G8B8 = 2,
    GB_PFT_R5G6B5 = 3,
    GB_PFT_A1R5G5B5 = 4,
    GB_PFT_A4R4G4B4 = 5,
    GB_PFT_P8 = 6,
    GB_PFT_A8 = 7,
    GB_PFT_X8R8G8B8 = 8,
    GB_PFT_X1R5G5B5 = 9,
    GB_PFT_X4R4G4B4 = 10
};

class gbPixelFormat {
public:
    gbPixelFmtType Type;
    int Bpp;
    gbColorQuad* Pal;
    unsigned int r_mask;
    unsigned int g_mask;
    unsigned int b_mask;
    unsigned int a_mask;
    unsigned int r_shift;
    unsigned int g_shift;
    unsigned int b_shift;
    unsigned int a_shift;

    // Methods (auto-generated)
    gbPixelFormat & operator=(gbPixelFormat const & p0);
    void Convert(unsigned char * p0, gbPixelFormat * p1, unsigned char * p2, int p3);
    void Init(int p0, unsigned int p1, unsigned int p2, unsigned int p3, unsigned int p4);
    void Init(int p0, struct gbColorQuad * p1);
    void Init(gbPixelFormat * p0);
    void Init(enum gbPixelFmtType p0);
    void Release();
};

// Globals
// Imported from gbengine.dll (IDA: PAL3.exe .idata entry for GBENGINE,
// IAT slot 0x0056A4F4) -> must be dllimport so MSVC6 emits the IAT-indirect
// access form the original binary used.
extern GBAPI double g_CurrentTime;
extern unsigned int g_CurrentTick;
