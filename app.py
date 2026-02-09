import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
from datetime import datetime
import threading
import time
from face_detector import FaceDetector


class FaceDetectionApp:
    """Main application class for face detection"""

    def __init__(self, root):
        self.root = root
        self.root.title("Face Detection Application")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2b2b2b')

        # Initialize variables
        self.cap = None
        self.is_running = False
        self.is_paused = False
        self.face_detector = FaceDetector()
        self.face_cards = []
        self.max_face_cards = 10
        self.last_face_capture_time = 0
        self.face_capture_interval = 2.0  # seconds

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_container = tk.Frame(self.root, bg='#2b2b2b')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel - Video and controls
        left_panel = tk.Frame(main_container, bg='#2b2b2b')
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Control buttons frame
        control_frame = tk.Frame(left_panel, bg='#2b2b2b')
        control_frame.pack(pady=(0, 10))

        # Style for buttons
        button_style = {
            'font': ('Arial', 12, 'bold'),
            'width': 12,
            'height': 2,
            'relief': tk.RAISED,
            'bd': 3
        }

        self.start_btn = tk.Button(
            control_frame,
            text="Start",
            command=self.start_capture,
            bg='#4CAF50',
            fg='white',
            activebackground='#45a049',
            **button_style
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.pause_btn = tk.Button(
            control_frame,
            text="Pause",
            command=self.pause_capture,
            bg='#FF9800',
            fg='white',
            activebackground='#e68900',
            state=tk.DISABLED,
            **button_style
        )
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(
            control_frame,
            text="Stop",
            command=self.stop_capture,
            bg='#f44336',
            fg='white',
            activebackground='#da190b',
            state=tk.DISABLED,
            **button_style
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Video display frame
        video_frame = tk.Frame(left_panel, bg='#1a1a1a', relief=tk.SUNKEN, bd=3)
        video_frame.pack(fill=tk.BOTH, expand=True)

        self.video_label = tk.Label(video_frame, bg='#1a1a1a')
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Status bar
        status_frame = tk.Frame(left_panel, bg='#2b2b2b')
        status_frame.pack(fill=tk.X, pady=(10, 0))

        self.status_label = tk.Label(
            status_frame,
            text="Status: Ready",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#00ff00',
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X)

        self.faces_count_label = tk.Label(
            status_frame,
            text="Faces Detected: 0",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#ffffff',
            anchor=tk.W
        )
        self.faces_count_label.pack(fill=tk.X)

        # Right panel - Face cards
        right_panel = tk.Frame(main_container, bg='#1a1a1a', relief=tk.SUNKEN, bd=3, width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(0, 0))
        right_panel.pack_propagate(False)

        # Face cards title
        title_label = tk.Label(
            right_panel,
            text="Captured Faces",
            font=('Arial', 14, 'bold'),
            bg='#1a1a1a',
            fg='#ffffff',
            pady=10
        )
        title_label.pack()

        # Scrollable frame for face cards
        canvas = tk.Canvas(right_panel, bg='#1a1a1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=canvas.yview)
        self.face_cards_frame = tk.Frame(canvas, bg='#1a1a1a')

        self.face_cards_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.face_cards_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def start_capture(self):
        """Start webcam capture"""
        if not self.is_running:
            self.cap = cv2.VideoCapture(0)

            if not self.cap.isOpened():
                messagebox.showerror("Error", "Could not open webcam")
                return

            self.is_running = True
            self.is_paused = False

            # Update button states
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL, text="Pause")
            self.stop_btn.config(state=tk.NORMAL)

            self.status_label.config(text="Status: Running")

            # Start video processing thread
            self.video_thread = threading.Thread(target=self.process_video, daemon=True)
            self.video_thread.start()

    def pause_capture(self):
        """Pause/resume frame processing"""
        self.is_paused = not self.is_paused

        if self.is_paused:
            self.pause_btn.config(text="Resume")
            self.status_label.config(text="Status: Paused")
        else:
            self.pause_btn.config(text="Pause")
            self.status_label.config(text="Status: Running")

    def stop_capture(self):
        """Stop capture and release camera""" 
        self.is_running = False
        self.is_paused = False

        if self.cap is not None:
            self.cap.release()
            self.cap = None

        # Update button states
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="Pause")
        self.stop_btn.config(state=tk.DISABLED)

        self.status_label.config(text="Status: Stopped")

        # Clear video display
        self.video_label.config(image='')

    def process_video(self):
        """Process video frames in a separate thread"""
        while self.is_running:
            if self.cap is None or not self.cap.isOpened():
                break

            ret, frame = self.cap.read()

            if not ret:
                messagebox.showerror("Error", "Failed to capture frame")
                self.stop_capture()
                break

            if not self.is_paused:
                # Detect faces
                faces = self.face_detector.detect_faces(frame)

                # Draw bounding boxes
                frame_with_faces = self.face_detector.draw_faces(frame, faces)

                # Update faces count
                self.faces_count_label.config(text=f"Faces Detected: {len(faces)}")

                # Capture face cards if interval has passed
                current_time = time.time()
                if (len(faces) > 0 and
                    current_time - self.last_face_capture_time >= self.face_capture_interval):
                    self.capture_face_card(frame, faces[0])
                    self.last_face_capture_time = current_time
            else:
                frame_with_faces = frame

            # Convert frame for display
            frame_rgb = cv2.cvtColor(frame_with_faces, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)

            # Resize to fit display
            display_width = 800
            display_height = int(img.height * (display_width / img.width))
            img = img.resize((display_width, display_height), Image.LANCZOS)

            img_tk = ImageTk.PhotoImage(image=img)

            # Update UI in main thread
            self.video_label.config(image=img_tk)
            self.video_label.image = img_tk

            # Small delay to control frame rate
            time.sleep(0.03)

    def capture_face_card(self, frame, face_rect):
        """Capture and display a face card"""
        # Extract face
        face_img = self.face_detector.extract_face(frame, face_rect)

        if face_img.size == 0:
            return

        # Get timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Convert to RGB and PIL Image
        face_rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        face_pil = Image.fromarray(face_rgb)

        # Resize for display
        face_pil = face_pil.resize((150, 150), Image.LANCZOS)
        face_tk = ImageTk.PhotoImage(image=face_pil)

        # Create card frame
        card_frame = tk.Frame(
            self.face_cards_frame,
            bg='#2b2b2b',
            relief=tk.RAISED,
            bd=2,
            padx=5,
            pady=5
        )
        card_frame.pack(pady=5, padx=5, fill=tk.X)

        # Face image
        face_label = tk.Label(card_frame, image=face_tk, bg='#2b2b2b')
        face_label.image = face_tk
        face_label.pack()

        # Timestamp
        time_label = tk.Label(
            card_frame,
            text=timestamp,
            font=('Arial', 9),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        time_label.pack()

        # Add to list
        self.face_cards.append(card_frame)

        # Remove oldest if exceeded limit
        if len(self.face_cards) > self.max_face_cards:
            oldest_card = self.face_cards.pop(0)
            oldest_card.destroy()

    def on_closing(self):
        """Handle window closing"""
        self.stop_capture()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = FaceDetectionApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
