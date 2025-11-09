import { RefObject } from 'react'

interface AudioPlayerProps {
  audioRef: RefObject<HTMLAudioElement>
  audioUrl: string | null
}

export default function AudioPlayer({ audioRef, audioUrl }: AudioPlayerProps) {
  if (!audioUrl) return null

  return (
    <div className="audio-player">
      <h3>Audio Player</h3>
      <audio ref={audioRef} controls src={audioUrl}>
        Your browser does not support the audio element.
      </audio>
    </div>
  )
}

