import { useRef, useEffect } from 'react';

const FADE_DURATION = 2; // seconds before end to start crossfade

interface CrossfadeVideoProps {
  src: string;
  className?: string;
}

export default function CrossfadeVideo({ src, className = '' }: CrossfadeVideoProps) {
  const videoARef = useRef<HTMLVideoElement>(null);
  const videoBRef = useRef<HTMLVideoElement>(null);
  const activeRef = useRef<'A' | 'B'>('A');

  useEffect(() => {
    const videoA = videoARef.current;
    const videoB = videoBRef.current;
    if (!videoA || !videoB) return;

    videoA.style.opacity = '1';
    videoB.style.opacity = '0';
    videoB.pause();

    const handleTimeUpdate = () => {
      const active = activeRef.current === 'A' ? videoA : videoB;
      const inactive = activeRef.current === 'A' ? videoB : videoA;

      if (active.duration && active.currentTime >= active.duration - FADE_DURATION) {
        inactive.currentTime = 0;
        inactive.play().catch(() => {});
        inactive.style.opacity = '1';
        active.style.opacity = '0';
        activeRef.current = activeRef.current === 'A' ? 'B' : 'A';
      }
    };

    videoA.addEventListener('timeupdate', handleTimeUpdate);
    videoB.addEventListener('timeupdate', handleTimeUpdate);

    return () => {
      videoA.removeEventListener('timeupdate', handleTimeUpdate);
      videoB.removeEventListener('timeupdate', handleTimeUpdate);
    };
  }, []);

  return (
    <>
      <video
        ref={videoARef}
        className={`${className} crossfade-video`}
        autoPlay
        muted
        playsInline
      >
        <source src={src} type="video/mp4" />
      </video>
      <video
        ref={videoBRef}
        className={`${className} crossfade-video`}
        muted
        playsInline
        preload="auto"
      >
        <source src={src} type="video/mp4" />
      </video>
    </>
  );
}
