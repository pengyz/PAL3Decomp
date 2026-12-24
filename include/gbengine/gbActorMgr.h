#pragma once

#include "gbengine/gbengine_export.h"
#include "gbengine/gbResManager.h"

class gbGfxManager;
class gbActor;

class GBAPI gbActorMgr {
public:
    gbResManager AllActorDef; // +0x0: actor resource manager, sizeof(gbActorMgr)=12 (PAL3::InitGFX operator new(0xCu))
    gbActorMgr(gbGfxManager *);
    gbActorMgr(const gbActorMgr &);
    ~gbActorMgr();
    gbActorMgr &operator=(const gbActorMgr &);
    void DestroyActor(gbActor *);
    gbActor *LoadActorFile(char *);
};
