# import os
# import sys
# import time
# from pptx import Presentation
# from pptx.util import Inches
# from gtts import gTTS
# import cv2
# import numpy as np
# from PIL import Image, ImageDraw, ImageFont, ImageFilter
# import textwrap
# from pydub import AudioSegment
# import ffmpeg

# # === New Imports for Gemini API ===
# import google.generativeai as genai

# # === CONFIG ===
# OUTPUT_DIR = "output"
# TOPIC_FILE = "ai_topic.txt"  # File to read the topic from

# def ensure_output_directory():
#     try:
#         os.makedirs(OUTPUT_DIR, exist_ok=True)
#         test_file = os.path.join(OUTPUT_DIR, ".test_write")
#         with open(test_file, "w") as f:
#             f.write("test")
#         os.remove(test_file)
#     except PermissionError:
#         raise RuntimeError(f"Permission denied: Cannot create or write to '{OUTPUT_DIR}' folder")
#     except Exception as e:
#         raise RuntimeError(f"Failed to create output directory: {e}")

# def read_topic():
#     try:
#         with open(TOPIC_FILE, "r") as f:
#             topic = f.read().strip()
#             if not topic:
#                 raise ValueError("Topic file is empty")
#             return topic
#     except FileNotFoundError:
#         raise FileNotFoundError(f"Topic file '{TOPIC_FILE}' not found. Please create one with your desired topic.")
#     except Exception as e:
#         raise RuntimeError(f"Failed to read topic: {e}")

# # === The new, AI-powered function to replace generate_script() ===
# def generate_script_with_ai(topic, num_slides=5):
#     """
#     Generates a presentation script for a given topic using the Gemini API.
#     """
#     # Configure the API key from the environment variable
#     api_key ='AIzaSyB--BNoD-5nTRXWeel6-gTNAaZkxSAl9hI'
#     if not api_key:
#         raise RuntimeError("GEMINI_API_KEY environment variable not found. Please set it with your API key.")
    
#     genai.configure(api_key=api_key)
    
#     model = genai.GenerativeModel('gemini-1.5-flash-latest')

#     prompt = (
#         f"Create a presentation script about '{topic}' with exactly {num_slides} slides. "
#         "The script must follow this specific format for each slide:\n"
#         "Slide X: [Title of slide]\n"
#         "Content: [A detailed paragraph of content for the slide]\n\n"
#         "Example:\n"
#         "Slide 1: Introduction to AI\n"
#         "Content: This presentation will provide an overview of Artificial Intelligence, its history, and its importance in modern technology.\n\n"
#         "Ensure the final output contains only the formatted script, with no extra conversation or introductions."
#     )

#     try:
#         response = model.generate_content(prompt)
#         script_text = response.text.strip()
        
#         # Simple validation
#         if "Slide 1:" not in script_text:
#              raise ValueError("AI did not return the expected script format.")

#         return script_text
#     except Exception as e:
#         raise RuntimeError(f"AI script generation failed: {e}")

# def parse_script(script_text):
#     slides = []
#     lines = script_text.split("\n")
#     current_slide = None
#     for line in lines:
#         line = line.strip()
#         if not line:
#             continue
#         if line.lower().startswith("slide"):
#             if current_slide:
#                 slides.append(current_slide)
#             current_slide = {"title": "", "content": ""}
#             current_slide["title"] = line.split(":", 1)[1].strip() if ":" in line else line
#         elif line.lower().startswith("content:") or (current_slide and current_slide["title"]):
#             if current_slide:
#                 current_slide["content"] += " " + (line.split(":", 1)[1].strip() if ":" in line else line)
#     if current_slide and current_slide["title"]:
#         slides.append(current_slide)
#     if not slides:
#         raise ValueError("No valid slides parsed from script. Ensure format is 'Slide X: Title\nContent: text'.")
#     return [(slide["title"], slide["content"].strip()) for slide in slides]

# def create_ppt(slides):
#     try:
#         prs = Presentation()
#         blank_slide_layout = prs.slide_layouts[6]

#         for title, content in slides:
#             slide = prs.slides.add_slide(blank_slide_layout)
#             title_shape = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
#             title_shape.text_frame.text = title

#             content_shape = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(4))
#             content_shape.text_frame.text = content

#         ppt_path = os.path.join(OUTPUT_DIR, "slides.pptx")
#         prs.save(ppt_path)
#         return ppt_path
#     except Exception as e:
#         raise RuntimeError(f"Failed to create PPT: {e}")

# def create_audio(script_text):
#     try:
#         tts = gTTS(script_text, lang='en')
#         audio_path = os.path.join(OUTPUT_DIR, "audio.mp3")
#         tts.save(audio_path)
#         return audio_path
#     except Exception as e:
#         raise RuntimeError(f"Failed to generate audio: {e}")

# def create_text_image(text, size=(1920, 1080), font_size=60):
#     try:
#         img = Image.new('RGB', size, color='white')
#         draw = ImageDraw.Draw(img)

#         # Gradient background
#         for y in range(size[1]):
#             r = 255
#             g = 255
#             b = 255 - int((y / size[1]) * (255 - 200))
#             draw.line((0, y, size[0], y), fill=(r, g, b))

#         # Draw bordered text area
#         text_area = (75, 75, size[0] - 75, size[1] - 75)
#         draw.rectangle(text_area, outline='black', width=4, fill=(255, 255, 255, 200))

#         # Load high-quality font
#         try:
#             font_path = "/System/Library/Fonts/Helvetica.ttc"
#             if not os.path.exists(font_path):
#                 font_path = "Roboto-Regular.ttf"
#                 if not os.path.exists(font_path):
#                     font_path = "arial.ttf"
#             font = ImageFont.truetype(font_path, font_size)
#             print(f"Using font: {font_path}")
#         except:
#             print("Warning: Using default font (may be less sharp)")
#             font = ImageFont.load_default()

#         title, content = text.split("\n\n", 1) if "\n\n" in text else (text, "")
        
#         title_lines = textwrap.wrap(title, width=30)
#         y_text = 80
#         for line in title_lines:
#             draw.text((77, y_text + 3), line, font=font, fill=(50, 50, 50))
#             draw.text((75, y_text), line, font=font, fill='black')
#             y_text += font_size + 15
        
#         content_lines = textwrap.wrap(content, width=45)
#         y_text += 30
#         for line in content_lines:
#             draw.text((77, y_text + 3), line, font=font, fill=(50, 50, 50))
#             draw.text((75, y_text), line, font=font, fill='black')
#             y_text += font_size + 10

#         img = img.resize((1280, 720), Image.Resampling.LANCZOS)
#         img_array = np.array(img)
#         return cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
#     except Exception as e:
#         raise RuntimeError(f"Failed to create text image: {e}")

# def create_video(audio_path, slides):
#     try:
#         width, height = 1280, 720
#         fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#         timestamp = time.strftime("%Y%m%d_%H%M%S")
#         video_path = os.path.join(OUTPUT_DIR, f"video_{timestamp}.mp4")
#         out = cv2.VideoWriter(video_path, fourcc, 24, (width, height))
        
#         audio = AudioSegment.from_file(audio_path)
#         audio_duration = len(audio) / 1000.0
#         duration_per_slide = audio_duration / len(slides) if slides else 5
#         fps = 24
#         frames_per_slide = int(duration_per_slide * fps)

#         for title, content in slides:
#             text = f"{title}\n\n{content}"
#             frame = create_text_image(text)
            
#             for _ in range(frames_per_slide):
#                 out.write(frame)
        
#         out.release()
        
#         video_stream = ffmpeg.input(video_path)
#         audio_stream = ffmpeg.input(audio_path)
#         output_path = os.path.join(OUTPUT_DIR, f"final_video_{timestamp}.mp4")
#         output = ffmpeg.output(
#             video_stream, audio_stream, output_path,
#             vcodec='libx264',
#             acodec='aac',
#             video_bitrate='8000k',
#             **{'crf': '18'},
#             strict='experimental'
#         )
#         ffmpeg.run(output, overwrite_output=True)
        
#         os.remove(video_path)
        
#         return output_path
#     except Exception as e:
#         raise RuntimeError(f"Failed to create video: {e}")

# def main():
#     try:
#         ensure_output_directory()

#         topic = read_topic()
#         print(f"Topic: {topic}")

#         print("Generating script with AI...")
#         script = generate_script_with_ai(topic)
#         print("Raw script generated by AI:", script)

#         slides = parse_script(script)
#         print("Parsed slides:", slides)

#         print("Creating presentation...")
#         ppt_path = create_ppt(slides)
#         print(f"Presentation saved: {ppt_path}")

#         print("Generating audio...")
#         audio_path = create_audio(script)
#         print(f"Audio saved: {audio_path}")

#         print("Creating video...")
#         video_path = create_video(audio_path, slides)
#         print(f"Video saved: {video_path}")

#         print(f"✅ Done. Check the '{OUTPUT_DIR}' folder for slides.pptx, audio.mp3, and a final video file.")
#     except Exception as e:
#         print(f"Error: {e}")
#         sys.exit(1)

# if __name__ == "__main__":
#     main()


import os
import sys
import time
from pptx import Presentation
from pptx.util import Inches
from gtts import gTTS
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
from pydub import AudioSegment
import ffmpeg
import google.generativeai as genai

print("Using Python:", sys.executable)

# === CONFIG ===
OUTPUT_DIR = "output"
TOPIC_FILE = "ai_topic.txt"  # File to read the topics from (one per line)

def ensure_output_directory():
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        # Test write permissions
        test_file = os.path.join(OUTPUT_DIR, ".test_write")
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
    except PermissionError:
        raise RuntimeError(f"Permission denied: Cannot create or write to '{OUTPUT_DIR}' folder")
    except Exception as e:
        raise RuntimeError(f"Failed to create output directory: {e}")

# === NEW FUNCTION: Reads topics as a list ===
def read_topics():
    try:
        with open(TOPIC_FILE, "r") as f:
            topics = [line.strip() for line in f if line.strip()]
            if not topics:
                raise ValueError("Topic file is empty. Please add one topic per line.")
            return topics
    except FileNotFoundError:
        raise FileNotFoundError(f"Topic file '{TOPIC_FILE}' not found. Create one with one topic per line.")
    except Exception as e:
        raise RuntimeError(f"Failed to read topics: {e}")

def generate_script_with_ai(topic, num_steps=5):
    """
    Generates a presentation script for a given topic using the Gemini API,
    with a strict format using 'Step' instead of 'Slide'.
    """
    api_key ='AIzaSyB--BNoD-5nTRXWeel6-gTNAaZkxSAl9hI'
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not found. Please set it with your API key.")
    
    genai.configure(api_key=api_key)
    
    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    prompt = (
        f"Generate a {num_steps}-step guide for the topic '{topic}'. "
        "Each step should have a title and a detailed content paragraph. "
        "Follow this exact, strict format, with no exceptions: "
        "Step X: [Title of step]\n"
        "Content: [A detailed paragraph explaining the step]\n\n"
        "Do not include any introductory sentences, conversational phrases, or concluding remarks. "
        "The output must begin directly with 'Step 1:'."
    )

    try:
        response = model.generate_content(prompt)
        script_text = response.text.strip()
        
        if "Step 1:" not in script_text:
             raise ValueError("AI did not return the expected script format. Received:\n" + script_text)

        return script_text
    except Exception as e:
        raise RuntimeError(f"AI script generation failed: {e}")

# === UPDATED FUNCTION to parse "Step" instead of "Slide" ===
def parse_script(script_text):
    slides = []
    lines = script_text.split("\n")
    current_slide = None
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.lower().startswith("step"):
            if current_slide:
                slides.append(current_slide)
            current_slide = {"title": "", "content": ""}
            current_slide["title"] = line.split(":", 1)[1].strip() if ":" in line else line
        elif line.lower().startswith("content:") or (current_slide and current_slide["title"]):
            if current_slide:
                current_slide["content"] += " " + (line.split(":", 1)[1].strip() if ":" in line else line)
    if current_slide and current_slide["title"]:
        slides.append(current_slide)
    if not slides:
        raise ValueError("No valid slides parsed from script. Ensure format is 'Step X: Title\nContent: text'.")
    return [(slide["title"], slide["content"].strip()) for slide in slides]

def create_ppt(slides):
    # This function remains the same.
    # It will create a separate PPT for each topic inside the loop.
    try:
        prs = Presentation()
        blank_slide_layout = prs.slide_layouts[6]

        for title, content in slides:
            slide = prs.slides.add_slide(blank_slide_layout)
            title_shape = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
            title_shape.text_frame.text = title
            content_shape = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(4))
            content_shape.text_frame.text = content
        
        # Save PPT with a unique name based on the topic
        sanitized_topic = "".join(c for c in slides[0][0] if c.isalnum() or c in (' ', '_')).rstrip().replace(' ', '_')[:30]
        ppt_path = os.path.join(OUTPUT_DIR, f"{sanitized_topic}_slides.pptx")
        prs.save(ppt_path)
        return ppt_path
    except Exception as e:
        raise RuntimeError(f"Failed to create PPT: {e}")

def create_audio(script_text, topic_title):
    # This function is modified to save audio with a unique name
    try:
        tts = gTTS(script_text, lang='en')
        sanitized_topic = "".join(c for c in topic_title if c.isalnum() or c in (' ', '_')).rstrip().replace(' ', '_')[:30]
        audio_path = os.path.join(OUTPUT_DIR, f"{sanitized_topic}_audio.mp3")
        tts.save(audio_path)
        return audio_path
    except Exception as e:
        raise RuntimeError(f"Failed to generate audio: {e}")

def create_text_image(text, size=(1920, 1080), font_size=60):
    # This function remains the same.
    # It will be called repeatedly for each step of each topic.
    try:
        img = Image.new('RGB', size, color='white')
        draw = ImageDraw.Draw(img)
        for y in range(size[1]):
            r = 255; g = 255; b = 255 - int((y / size[1]) * (255 - 200))
            draw.line((0, y, size[0], y), fill=(r, g, b))
        text_area = (75, 75, size[0] - 75, size[1] - 75)
        draw.rectangle(text_area, outline='black', width=4, fill=(255, 255, 255, 200))
        try:
            font_path = "/System/Library/Fonts/Helvetica.ttc"
            if not os.path.exists(font_path):
                font_path = "Roboto-Regular.ttf"
                if not os.path.exists(font_path):
                    font_path = "arial.ttf"
            font = ImageFont.truetype(font_path, font_size)
        except:
            font = ImageFont.load_default()
        title, content = text.split("\n\n", 1) if "\n\n" in text else (text, "")
        title_lines = textwrap.wrap(title, width=30)
        y_text = 80
        for line in title_lines:
            draw.text((77, y_text + 3), line, font=font, fill=(50, 50, 50))
            draw.text((75, y_text), line, font=font, fill='black')
            y_text += font_size + 15
        content_lines = textwrap.wrap(content, width=45)
        y_text += 30
        for line in content_lines:
            draw.text((77, y_text + 3), line, font=font, fill=(50, 50, 50))
            draw.text((75, y_text), line, font=font, fill='black')
            y_text += font_size + 10
        img = img.resize((1280, 720), Image.Resampling.LANCZOS)
        img_array = np.array(img)
        return cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    except Exception as e:
        raise RuntimeError(f"Failed to create text image: {e}")

def create_video(audio_path, slides, topic_title):
    # This function is modified to save the video with a unique name
    try:
        width, height = 1280, 720
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        sanitized_topic = "".join(c for c in topic_title if c.isalnum() or c in (' ', '_')).rstrip().replace(' ', '_')[:30]
        video_temp_path = os.path.join(OUTPUT_DIR, f"{sanitized_topic}_temp_video_{timestamp}.mp4")
        out = cv2.VideoWriter(video_temp_path, fourcc, 24, (width, height))
        
        audio = AudioSegment.from_file(audio_path)
        audio_duration = len(audio) / 1000.0
        duration_per_slide = audio_duration / len(slides) if slides else 5
        fps = 24
        frames_per_slide = int(duration_per_slide * fps)

        for title, content in slides:
            text = f"{title}\n\n{content}"
            frame = create_text_image(text)
            for _ in range(frames_per_slide):
                out.write(frame)
        
        out.release()
        
        video_stream = ffmpeg.input(video_temp_path)
        audio_stream = ffmpeg.input(audio_path)
        output_path = os.path.join(OUTPUT_DIR, f"final_{sanitized_topic}_{timestamp}.mp4")
        output = ffmpeg.output(
            video_stream, audio_stream, output_path,
            vcodec='libx264',
            acodec='aac',
            video_bitrate='8000k',
            **{'crf': '18'},
            strict='experimental'
        )
        ffmpeg.run(output, overwrite_output=True)
        
        os.remove(video_temp_path)
        
        return output_path
    except Exception as e:
        raise RuntimeError(f"Failed to create video: {e}")

# === The new main function with the topic loop ===
def main():
    try:
        ensure_output_directory()

        topics = read_topics()
        print(f"Found {len(topics)} topics to process.")
        
        for topic in topics:
            print(f"\n--- Processing Topic: {topic} ---")

            try:
                # 1. Generate script with AI
                script = generate_script_with_ai(topic)
                print("Script generated successfully.")

                # 2. Parse the script into steps
                slides = parse_script(script)
                print(f"Parsed into {len(slides)} steps.")

                # 3. Create PPT
                ppt_path = create_ppt(slides)
                print(f"Presentation saved: {ppt_path}")

                # 4. Generate audio
                audio_path = create_audio(script, topic)
                print(f"Audio saved: {audio_path}")

                # 5. Create and merge video
                video_path = create_video(audio_path, slides, topic)
                print(f"Video saved: {video_path}")

                print(f"✅ Finished with topic: {topic}")

            except Exception as e:
                print(f"Error processing topic '{topic}': {e}")
                # Continue to the next topic even if one fails
                continue
        
        print("\nAll topics processed. Check the 'output' folder.")

    except Exception as e:
        print(f"A fatal error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()