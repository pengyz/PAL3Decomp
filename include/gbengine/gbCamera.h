#pragma once

#include "gbengine/gbengine_export.h"

#include "gbengine/gbengine_types.h"

// Forward declarations
class gbGfxManager;
class gbCamera;

// gbViewPort - viewport structure
struct gbViewPort {
    int x;
    int y;
    int width;
    int height;
    float minz;
    float maxz;
};


/* ======================================================================== */
/* gbCamControler - camera controller base class                            */
/*                                                                          */
/* Has vtable with virtual destructor and virtual Update method.            */
/* Exported: constructor, copy constructor, operator=, vftable              */
/* ======================================================================== */

class gbCamControler {
public:
    int type;               // +0x04: controller type
    gbCamera* pCamera;      // +0x08: owning camera
    int _pad0C;             // +0x0C: padding
    double curTime;         // +0x10: accumulated time
    double blendTime;       // +0x18: blend duration (-1 = infinite)

    gbCamControler(void);
    gbCamControler(const gbCamControler& other);
    gbCamControler& operator=(const gbCamControler& other);
    virtual ~gbCamControler();
    virtual void Update(double deltaTime);
};


/* ======================================================================== */
/* gbCamSpringControl - spring camera controller                            */
/*                                                                          */
/* Inherits gbCamControler. Provides spring-based camera following.         */
/* ======================================================================== */

class gbCamSpringControl : public gbCamControler {
public:
    gbVec3D targetPos;      // +0x20
    gbQuaternion targetQuat; // +0x2C
    float speed;            // +0x3C

    gbCamSpringControl(void);
    gbCamSpringControl(const gbCamSpringControl& other);
    gbCamSpringControl& operator=(const gbCamSpringControl& other);
    virtual void Update(double deltaTime);
};


/* ======================================================================== */
/* gbCamQuakeControl - quake/shake camera controller                        */
/*                                                                          */
/* Inherits gbCamControler. Provides camera shake/quake effects.            */
/* ======================================================================== */

class gbCamQuakeControl : public gbCamControler {
public:
    gbVec3D basePosition;   // +0x20
    gbVec3D amplitude;      // +0x2C
    double angle;           // +0x38

    gbCamQuakeControl(void);
    gbCamQuakeControl(const gbCamQuakeControl& other);
    gbCamQuakeControl& operator=(const gbCamQuakeControl& other);
    virtual void Update(double deltaTime);
};


/* ======================================================================== */
/* gbCamera - view camera with frustum clipping                             */
/*                                                                          */
/* sizeof = 0x178                                                           */
/* All method signatures match the original DLL exports exactly.            */
/* ======================================================================== */

class gbCamera {
public:
    float fov;                      // +0x00
    float OrthoSize;                // +0x04
    float Wscreen;                  // +0x08
    float Hscreen;                  // +0x0C
    float zNear;                    // +0x10
    float zFar;                     // +0x14
    gbViewPort Viewport;            // +0x18 (0x18 bytes)
    float Plane[6][4];             // +0x30 (0x60 bytes) - 6 frustum planes (nx, ny, nz, d)
    int numPlane;                   // +0x90
    gbMatrix4 ViewMatrix;           // +0x94 (0x40 bytes)
    gbMatrix4 InvVMatrix;           // +0xD4 (0x40 bytes)
    gbCamControler* pControl[16];   // +0x114 (0x40 bytes)
    int CurCtrl;                    // +0x154
    gbGfxManager* pGfxMgr;         // +0x158
    gbVec3D eyeLoc;                 // +0x15C (0x0C bytes)
    gbQuaternion eyeDir;            // +0x168 (0x10 bytes)
    // Total: 0x178

    // Helper methods
    void BuildProjMatrix(gbMatrix4* proj);
    void BuildFrustumPlanes(gbMatrix4* viewProj);
    void BuildViewFromQuaternion();

    // Constructor and operator=
    GBAPI gbCamera(gbGfxManager* gfxMgr);
    GBAPI gbCamera& operator=(const gbCamera& other);

    // Simple getters/setters
    GBAPI void SetEyeLoc(float x, float y, float z);
    GBAPI void SetEyeDir(gbQuaternion* dir);
    GBAPI void SetOrthoSize(float size);
    GBAPI void SetFOV(float f);
    GBAPI void SetZRange(float nearZ, float farZ);
    GBAPI float GetZNear(void);
    GBAPI float GetZFar(void);
    // 暴露批1 返工 2026-10-06：C2039 补（体证：this->ViewMatrix+0x94/Plane+0x64=gbCamera 布局内 ✓）
    int RenderPost(void *);  // PAL3 0x4BE460 [签名对齐 2026-11-22] decomp 快照
                             // gbCamera_RenderPostvoid_004be460=void*形(int/void* ABI同宽, C2511 实证失配)
    GBAPI float GetFOV(void);
    GBAPI float GetOrthoSize(void);
    GBAPI float GetAspect(void);
    GBAPI void RotateVector(gbVec3D* in, gbVec3D* out);
    GBAPI gbMatrix4* GetViewMatrix(void);
    GBAPI gbMatrix4* GetInvViewMatrix(void);
    GBAPI gbCamControler* GetCurControl(void);
    GBAPI int IsCurCtrlDefault(void);

    // View setup methods
    GBAPI void SetLookAt(gbVec3D* eye, gbVec3D* target, gbVec3D* up);
    GBAPI void SetAsCurrent(int mode);

private:
    GBAPI void GetViewSizeOnNearPlane(float& w, float& h);

public:
    GBAPI void SetDimention(int w, int h);

    // Frustum clipping methods
    GBAPI unsigned int ClipAABBox(gbVec3D* vMin, gbVec3D* vMax, unsigned int flags);
    GBAPI int ClipOBBox(gbOBBox* obb);
    GBAPI int ClipPoint(gbVec3D* pt);
    GBAPI int ClipSphere(gbVec3D* center, float radius);

    // Coordinate transformation methods
    GBAPI void PointScrToWorld(float sx, float sy, gbVec3D* worldPt);
    GBAPI void PointWorldToEye(gbVec3D* worldPt, gbVec3D* eyePt);
    GBAPI void PointScrToEye(float sx, float sy, gbVec3D* eyePt);
    GBAPI void PointEyeToScr(gbVec3D* eyePt, float& sx, float& sy);
    GBAPI void PointEyeToScr(gbVec3D* eyePt, gbVec3D* scrPt);
    GBAPI void PointEyetoWorld(gbVec3D* eyePt, gbVec3D* worldPt);
    GBAPI void PointWorldToScr(gbVec3D* worldPt, float& sx, float& sy);
    GBAPI void GetRayToScreen(float sx, float sy, gbRay* ray);
    GBAPI void GetViewPort(float& x, float& y, float& w, float& h);
    GBAPI void PointDevToScr(int* dx, int* dy, float sx, float sy);
    GBAPI void RotateVector(gbVec3D* in, gbVec3D* out, gbAxis axis);
    GBAPI void OffsetZBuffer(double offset);
    GBAPI void RecoverZBuffer(void);
    GBAPI void MoveInEyeDir(float dist);
    GBAPI void Update(double deltaTime);
    GBAPI void AddControler(gbCamControler* ctrl, double blendTime);
    GBAPI void PointWorld2Scr_NR(gbVec3D* worldPt, float& sx, float& sy);
};
