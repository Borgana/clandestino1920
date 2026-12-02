import {Composition} from 'remotion';
import {Reel, type ReelProps} from './Reel';
import {Vertido, type VertidoProps} from './Vertido';

const porDefecto: ReelProps = {
  tema: 'Cóctel de la casa',
  slides: [],
  caption: '',
  hashtags: '#clandestino1920 #salamanca #callezamora66',
};

export const RemotionRoot = () => (
    <>
      <Composition
    id="Reel"
    component={Reel}
    durationInFrames={300}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={porDefecto}
    calculateMetadata={({props}) => {
      const n = Math.max(1, props.slides?.length ?? 3);
      return {durationInFrames: 45 + n * 75 + 80};
    }}
  />

      <Composition
        id="Vertido"
        component={Vertido}
        durationInFrames={190}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={
          {
            escena: [],
            tema: 'Cóctel de la casa',
            marca: 'CLANDESTINO 1920',
          } as VertidoProps
        }
      />
    </>
  );
