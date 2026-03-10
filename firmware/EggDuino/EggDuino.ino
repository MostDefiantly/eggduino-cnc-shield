#include "config.h"
#include "EBBHardware.h"

EBBHardware ebb(Serial);

void setup()
{
    Serial.begin(115200);
    ebb.init();
}

void loop()
{
    ebb.processEvents();
}
