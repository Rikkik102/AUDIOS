import ffmpeg
import os


def build_audio_track(video_path, sound_suggestions, sounds_folder="sounds"):
    input_video = ffmpeg.input(video_path)

    probe = ffmpeg.probe(video_path)
    has_audio = any(stream['codec_type'] == 'audio' for stream in probe['streams'])

    if has_audio:
        base_audio = input_video.audio.filter('volume', 0.6)
    else:
        base_audio = ffmpeg.input('anullsrc', f='lavfi', t=60).audio

    audio_layers = [base_audio]

    for s in sound_suggestions:
        sound_file = os.path.join(sounds_folder, f"{s['sound']}.wav")

        effect = ffmpeg.input(sound_file, stream_loop=-1)

        start = s["start"]
        end = s["end"]
        duration = end - start
        volume = s.get("volume", 1.0)

        # Trim to exact duration
        trimmed = effect.filter('atrim', duration=duration)

        # Set volume
        adjusted = trimmed.filter('volume', volume)

        # Delay
        ms_delay = int(start * 1000)
        delayed = adjusted.filter('adelay', f"{ms_delay}|{ms_delay}")

        # Ensure stereo
        final_effect = delayed.filter('aformat', channel_layouts='stereo')

        audio_layers.append(final_effect)

    # --- MIX everything together ---
    mixed_audio = ffmpeg.filter(
        audio_layers,
        'amix',
        inputs=len(audio_layers),
        duration='first',
        dropout_transition=0
    )

    return input_video, mixed_audio


def render_video(video_path, sound_suggestions, output_path):
    video, mixed_audio = build_audio_track(video_path, sound_suggestions)

    (
        ffmpeg
        .output(video.video, mixed_audio, output_path, vcodec='copy')
        .run(overwrite_output=True)
    )