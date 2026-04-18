import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from google.cloud import texttospeech
import os
import subprocess
import whisper
from pathlib import Path

class SpeechAndSubtitles:

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Text-to-Speech and Subtitles Generator")

        # Text box for the prompt
        tk.Label(self.window, text="Enter prompt:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.prompt_box = tk.Text(self.window, width=40, height=5, wrap="word")
        self.prompt_box.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

        # Text box for the script
        tk.Label(self.window, text="Enter script:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.script_box = tk.Text(self.window, width=40, height=10, wrap="word")
        self.script_box.grid(row=3, column=0, columnspan=2, padx=10, pady=10)

        # Text box for the file name
        tk.Label(self.window, text="Enter file name (without extension):").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.filename_box = tk.Entry(self.window, width=30)
        self.filename_box.grid(row=5, column=0, padx=10, pady=10)

        # Text box for the save path
        tk.Label(self.window, text="Enter save path:").grid(row=6, column=0, padx=10, pady=10, sticky="w")
        self.path_box = tk.Entry(self.window, width=30)
        self.path_box.grid(row=7, column=0, padx=10, pady=10)

        # Dropdown for voice selection
        tk.Label(self.window, text="Select Voice Model:").grid(row=8, column=0, padx=10, pady=10, sticky="w")
        self.voice_var = tk.StringVar()
        self.voice_dropdown = ttk.Combobox(self.window, textvariable=self.voice_var, state="readonly")
        self.voice_dropdown["values"] = ["en-US-Studio-Q", "en-US-Studio-O"]
        self.voice_dropdown.grid(row=9, column=0, padx=10, pady=10)
        self.voice_dropdown.current(0)  # Set default selection

        # Generate button
        self.generate_button = tk.Button(self.window, text="Generate Audio", command=self.generate_audio)
        self.generate_button.grid(row=10, column=0, columnspan=2, padx=10, pady=10)

        self.window.mainloop()

    def generate_audio(self):
        # Get inputs from the GUI
        prompt = self.prompt_box.get("1.0", "end").strip()
        script = self.script_box.get("1.0", "end").strip()
        file_name = self.filename_box.get().strip()
        save_path = self.path_box.get().strip()

        if not save_path:
            save_path = os.path.expanduser("~/Documents")  # Default to Documents folder

        if not prompt or not script or not file_name:
            messagebox.showerror("Error", "Prompt, script, and file name must not be empty!")
            return

        # Ensure save_path exists
        os.makedirs(save_path, exist_ok=True)

        # Generate audio for the prompt
        prompt_output = os.path.join(save_path, f"{file_name}_PROMPT.mp3")
        self.synthesize_text(prompt, prompt_output)

        # Generate subtitles for the prompt
        prompt_subtitles_output = os.path.join(save_path, f"subtitles_PROMPT.srt")
        self.generate_prompt_subtitles(prompt, prompt_output, prompt_subtitles_output)

        # Save paths for prompt audio and subtitles
        with open("pathFolder/subtitles_PROMPT_path.txt", "w") as f:
            f.write(f"{prompt_subtitles_output}\n{self.duration}")

        # Get prompt duration
        prompt_duration = self.get_audio_duration(prompt_output)

        # Split script into 4500-character chunks
        script_chunks = [script[i:i+4500] for i in range(0, len(script), 4500)]

        # Generate audio for the script
        audio_files = []
        for idx, chunk in enumerate(script_chunks):
            chunk_output = os.path.join(save_path, f"{file_name}_part{idx + 1}.mp3")
            self.synthesize_text(chunk, chunk_output)
            audio_files.append(chunk_output)

        # Merge the audio files using ffmpeg
        script_output = os.path.join(save_path, f"{file_name}_SCRIPT.mp3")
        self.merge_audio_files(audio_files, script_output)

        # Generate subtitles for the script with offset
        script_subtitles_output = os.path.join(save_path, f"subtitles_SCRIPT.srt")
        self.generate_script_subtitles(script_output, script_subtitles_output, prompt_duration)

        # Save paths for script audio and subtitles
        with open("pathFolder/subtitles_SCRIPT_path.txt", "w") as f:
            f.write(script_subtitles_output)

        # Combine PROMPT and SCRIPT into FINAL
        final_output = os.path.join(save_path, f"{file_name}_FINAL.mp3")
        self.merge_audio_files([prompt_output, script_output], final_output)

        # Combine subtitles for FINAL
        final_subtitles_output = os.path.join(save_path, f"subtitles_FINAL.srt")
        self.combine_subtitles(prompt_subtitles_output, script_subtitles_output, final_subtitles_output)

        # Save paths for final audio and subtitles
        with open("pathFolder/final_audio_path.txt", "w") as f:
            f.write(final_output)

        with open("pathFolder/subtitles_FINAL_path.txt", "w") as f:
            f.write(final_subtitles_output)

        # Save paths for the folder where it's saved
        with open("pathFolder/saved_folder.txt","w") as f:
            f.write(save_path)
            
        # Update character count tracking
        self.update_character_tracking(len(prompt), len(script))

        subprocess.run(["ffmpegExecution.exe"], check=True)
        messagebox.showinfo("Execution Complete", "FFmpeg execution finished successfully!")

        messagebox.showinfo("Success", "Audio and subtitles have been generated successfully!")

    def synthesize_text(self, text, output_path):
        client = texttospeech.TextToSpeechClient()
        input_text = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name=self.voice_var.get()
        )
        # Adjust speaking rate to 130% (1.3x speed)
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.3
        )

        try:
            response = client.synthesize_speech(
                input=input_text,
                voice=voice,
                audio_config=audio_config
            )
            with open(output_path, "wb") as out:
                out.write(response.audio_content)
        except Exception as e:
            messagebox.showerror("Error", f"Error generating audio: {e}")


    def merge_audio_files(self, audio_files, output_path):
        try:
            concat_file = "concat_list.txt"
            with open(concat_file, "w") as f:
                for audio_file in audio_files:
                    f.write(f"file '{audio_file}'\n")

            subprocess.run(
                ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", output_path],
                check=True
            )
            os.remove(concat_file)
            for audio_file in audio_files:
                os.remove(audio_file)
        except Exception as e:
            messagebox.showerror("Error", f"Error merging audio files: {e}")

    def generate_prompt_subtitles(self, prompt, audio_path, output_srt_path):
        try:
            duration = self.get_audio_duration(audio_path)
            subtitles = [
                f"1\n00:00:00,000 --> {self.format_time(duration)}\n{prompt}\n"
            ]
            with open(output_srt_path, "w", encoding="utf-8") as f:
                f.writelines(subtitles)

            self.duration = duration
        except Exception as e:
            messagebox.showerror("Error", f"Error generating prompt subtitles: {e}")

    def generate_script_subtitles(self, audio_path, output_srt_path, offset):
        try:
            model = whisper.load_model("base")
            result = model.transcribe(audio_path, word_timestamps=True)

            subtitles = []
            subtitle_index = 1
            for segment in result["segments"]:
                for word_info in segment["words"]:
                    start = word_info.get("start") + offset
                    end = word_info.get("end") + offset
                    word = word_info.get("word", "").strip()

                    if not word or start is None or end is None:
                        continue

                    start_time = self.format_time(start)
                    end_time = self.format_time(end)
                    subtitles.append(f"{subtitle_index}\n{start_time} --> {end_time}\n{word}\n")
                    subtitle_index += 1

            with open(output_srt_path, "w", encoding="utf-8") as f:
                f.writelines(subtitles)
        except Exception as e:
            messagebox.showerror("Error", f"Error generating script subtitles: {e}")

    def combine_subtitles(self, prompt_srt_path, script_srt_path, final_srt_path):
        try:
            with open(prompt_srt_path, "r", encoding="utf-8") as f:
                prompt_subtitles = f.read()

            with open(script_srt_path, "r", encoding="utf-8") as f:
                script_subtitles = f.read()

            with open(final_srt_path, "w", encoding="utf-8") as f:
                f.write(prompt_subtitles + "\n" + script_subtitles)
        except Exception as e:
            messagebox.showerror("Error", f"Error combining subtitles: {e}")

    def get_audio_duration(self, audio_path):
        try:
            result = subprocess.run(
                ["ffprobe", "-i", audio_path, "-show_entries", "format=duration", "-v", "quiet", "-of", "csv=p=0"],
                capture_output=True, text=True, check=True
            )
            return float(result.stdout.strip())
        except Exception as e:
            messagebox.showerror("Error", f"Error getting audio duration: {e}")
            return 0

    @staticmethod
    def format_time(seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds_int = int(seconds % 60)
        milliseconds = int((seconds - int(seconds)) * 1000)
        return f"{hours:02}:{minutes:02}:{seconds_int:02},{milliseconds:03}"

    def update_character_tracking(self, prompt_length, script_length):
        try:
            total_characters = prompt_length + script_length
            character_tracking_file = "characterTracking.txt"

            # Read current character count from file
            if os.path.exists(character_tracking_file):
                with open(character_tracking_file, "r") as f:
                    current_count = int(f.read().strip())
            else:
                current_count = 0

            # Update character count
            new_count = current_count + total_characters
            with open(character_tracking_file, "w") as f:
                f.write(str(new_count))
        except Exception as e:
            messagebox.showerror("Error", f"Error updating character tracking: {e}")


if __name__ == "__main__":

    SpeechAndSubtitles()
