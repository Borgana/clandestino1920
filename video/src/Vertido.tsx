import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  useCurrentFrame,
} from 'remotion';

export type VertidoProps = {
  escena: string[];
  tema: string;
  marca: string;
};

const SERIF = 'Georgia, "Times New Roman", serif';
const MONO = 'Consolas, "Courier New", monospace';
const ORO = '#E9B96E';
const CREMA = '#FFF8EC';

const FADE = 16;

/* ventana visible de cada fotograma: el siguiente entra antes de que salga el anterior */
const VENTANAS: [number, number][] = [
  [0, 62],
  [50, 122],
  [110, 190],
];

const capa = (
  frame: number,
  [inicio, fin]: [number, number],
  idx: number
): {opacity: number; scale: number} => {
  const opacity = interpolate(
    frame,
    [inicio - FADE, inicio, fin - FADE, fin],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
  );
  // cada capa avanza un poco, para que el conjunto no parezca una presentación
  const progreso = interpolate(frame, [inicio - FADE, fin], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return {opacity, scale: 1.03 + progreso * 0.045 + idx * 0.004};
};

export const Vertido: React.FC<VertidoProps> = ({escena, tema, marca}) => {
  const frame = useCurrentFrame();

  // destello cálido que recorre la imagen durante el vertido
  const brillo = interpolate(frame, [30, 130], [-40, 140], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const opBrillo = interpolate(frame, [30, 60, 110, 130], [0, 0.55, 0.55, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const opTitulo = interpolate(frame, [128, 156], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const sube = interpolate(frame, [128, 156], [22, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{backgroundColor: '#0B0806', overflow: 'hidden'}}>
      {escena.slice(0, 3).map((src, i) => {
        const {opacity, scale} = capa(frame, VENTANAS[i], i);
        if (opacity <= 0.001) return null;
        return (
          <AbsoluteFill key={i} style={{opacity}}>
            <Img
              src={src}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${scale})`,
              }}
            />
          </AbsoluteFill>
        );
      })}

      {/* brillo del cristal */}
      <AbsoluteFill
        style={{
          opacity: opBrillo,
          background: `linear-gradient(105deg, transparent ${brillo - 18}%, rgba(255,236,196,.28) ${brillo}%, transparent ${brillo + 18}%)`,
          mixBlendMode: 'screen',
        }}
      />

      {/* viñeta */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 38%, rgba(0,0,0,.78) 100%)',
        }}
      />

      {/* marca arriba */}
      <div
        style={{
          position: 'absolute',
          top: 92,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: MONO,
          fontSize: 25,
          letterSpacing: 8,
          color: ORO,
          textShadow: '0 2px 10px #000',
        }}
      >
        {marca}
      </div>

      {/* cierre con el nombre del cóctel */}
      <div
        style={{
          position: 'absolute',
          left: 68,
          right: 68,
          bottom: 250,
          opacity: opTitulo,
          transform: `translateY(${sube}px)`,
        }}
      >
        <div style={{width: 84, height: 4, background: ORO, marginBottom: 22}} />
        <div
          style={{
            fontFamily: SERIF,
            fontSize: 92,
            lineHeight: 1,
            color: CREMA,
            textShadow: '0 8px 30px rgba(0,0,0,.9)',
          }}
        >
          {tema}
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: MONO,
            fontSize: 20,
            letterSpacing: 6,
            color: '#CBBFA0',
          }}
        >
          CALLE ZAMORA 66 · TE ESPERAMOS
        </div>
      </div>
    </AbsoluteFill>
  );
};
