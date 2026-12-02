import React from 'react';
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export type Slide = {src: string; titulo: string; texto: string};
export type ReelProps = {
  tema: string;
  slides: Slide[];
  caption: string;
  hashtags: string;
};

const SERIF = 'Georgia, "Times New Roman", serif';
const MONO = 'Consolas, "Courier New", monospace';
const ORO = '#E9B96E';
const CREMA = '#FFF8EC';

const Vineta: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,.75) 100%)',
      pointerEvents: 'none',
    }}
  />
);

const Marca: React.FC<{tema?: string}> = ({tema}) => (
  <div
    style={{
      position: 'absolute',
      top: 90,
      left: 0,
      right: 0,
      textAlign: 'center',
      fontFamily: MONO,
      fontSize: 26,
      letterSpacing: 8,
      color: ORO,
      textShadow: '0 2px 10px #000',
    }}
  >
    CLANDESTINO 1920{tema ? ` · ${tema.toUpperCase()}` : ''}
  </div>
);

const Intro: React.FC<{tema: string}> = ({tema}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const linea = spring({frame: frame - 12, fps, config: {damping: 200}});
  const sube = interpolate(frame, [0, 20], [30, 0], {extrapolateRight: 'clamp'});
  const op = interpolate(frame, [0, 16], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 50% 40%, #2A1608 0%, #100A05 70%)',
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      <div style={{opacity: op, transform: `translateY(${sube}px)`, textAlign: 'center'}}>
        <div style={{fontFamily: MONO, fontSize: 24, letterSpacing: 10, color: ORO}}>
          SPEAKEASY · SALAMANCA
        </div>
        <div
          style={{
            fontFamily: SERIF,
            fontSize: 96,
            color: CREMA,
            marginTop: 26,
            lineHeight: 1,
            letterSpacing: 2,
          }}
        >
          {tema}
        </div>
        <div
          style={{
            height: 3,
            width: 260 * linea,
            background: ORO,
            margin: '34px auto 0',
            opacity: 0.9,
          }}
        />
      </div>
      <Vineta />
    </AbsoluteFill>
  );
};

const SlideView: React.FC<{s: Slide; dur: number}> = ({s, dur}) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, dur], [1.05, 1.15]);
  const op = interpolate(frame, [0, 10, dur - 10, dur], [0, 1, 1, 0]);
  const sube = interpolate(frame, [0, 18], [26, 0], {extrapolateRight: 'clamp'});
  const tamTitulo = s.titulo.length > 24 ? 58 : s.titulo.length > 16 ? 66 : 76;
  const tamTexto = s.texto.length > 110 ? 30 : s.texto.length > 70 ? 34 : 40;
  return (
    <AbsoluteFill style={{opacity: op}}>
      <AbsoluteFill style={{transform: `scale(${zoom})`}}>
        <Img src={s.src} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 32%, rgba(0,0,0,.88) 100%)',
        }}
      />
      <div style={{position: 'absolute', left: 68, right: 68, bottom: 300}}>
        <div
          style={{
            width: 84,
            height: 4,
            background: ORO,
            marginBottom: 22,
            opacity: 0.9,
          }}
        />
        <div
          style={{
            fontFamily: SERIF,
            fontSize: tamTitulo,
            lineHeight: 1.02,
            color: CREMA,
            textShadow: '0 6px 26px rgba(0,0,0,.9)',
            transform: `translateY(${sube}px)`,
          }}
        >
          {s.titulo}
        </div>
        <div
          style={{
            fontFamily: SERIF,
            fontSize: tamTexto,
            lineHeight: 1.3,
            overflowWrap: 'break-word',
            color: '#E8DCC0',
            marginTop: 18,
            textShadow: '0 4px 18px rgba(0,0,0,.9)',
            opacity: 0.95,
          }}
        >
          {s.texto}
        </div>
      </div>
      <Marca />
      <Vineta />
    </AbsoluteFill>
  );
};

const Outro: React.FC<{caption: string; hashtags: string}> = ({caption, hashtags}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entra = spring({frame, fps, config: {damping: 200}});
  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 50% 45%, #241206 0%, #0C0704 72%)',
        justifyContent: 'center',
        alignItems: 'center',
        padding: 90,
      }}
    >
      <div
        style={{
          fontFamily: SERIF,
          fontSize: 54,
          lineHeight: 1.35,
          color: CREMA,
          textAlign: 'center',
          opacity: entra,
          whiteSpace: 'pre-wrap',
        }}
      >
        {caption}
      </div>
      <div
        style={{
          marginTop: 46,
          fontFamily: MONO,
          fontSize: 26,
          letterSpacing: 3,
          color: ORO,
          textAlign: 'center',
          opacity: entra,
        }}
      >
        {hashtags}
      </div>
      <div
        style={{
          marginTop: 70,
          fontFamily: MONO,
          fontSize: 20,
          letterSpacing: 6,
          color: '#8FBF6E',
          opacity: entra * 0.9,
        }}
      >
        CALLE ZAMORA 66 · TE ESPERAMOS
      </div>
      <Vineta />
    </AbsoluteFill>
  );
};

export const Reel: React.FC<ReelProps> = ({tema, slides, caption, hashtags}) => {
  const dur = 75;
  return (
    <AbsoluteFill style={{backgroundColor: '#0B0806'}}>
      <Sequence from={0} durationInFrames={45}>
        <Intro tema={tema} />
      </Sequence>
      {slides.map((s, i) => (
        <Sequence key={i} from={45 + i * dur} durationInFrames={dur}>
          <SlideView s={s} dur={dur} />
        </Sequence>
      ))}
      <Sequence from={45 + slides.length * dur} durationInFrames={80}>
        <Outro caption={caption} hashtags={hashtags} />
      </Sequence>
    </AbsoluteFill>
  );
};
