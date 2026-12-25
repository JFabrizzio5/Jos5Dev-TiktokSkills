import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {DUR as DE, Ejemplo} from './Ejemplo';
const T = {width: 1080, height: 1920, fps: 60} as const;
registerRoot(() => <><Composition id="ejemplo" component={Ejemplo} {...T} durationInFrames={Math.round(DE * 60)} /></>);
