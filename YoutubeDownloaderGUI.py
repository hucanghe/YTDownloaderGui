import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp
from threading import Thread
import json

class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Video Downloader")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        
        # Set protocol for window close button
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.available_formats = []
        self.setup_ui()
        
    def setup_ui(self):
        # Configure style
        style = ttk.Style()
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0')
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="YouTube Video Downloader", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # URL input
        ttk.Label(main_frame, text="YouTube URL:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, width=60, font=("Arial", 9))
        self.url_entry.grid(row=1, column=1, pady=5, padx=(10, 0), sticky=(tk.W, tk.E))
        
        # Get Info button
        self.info_btn = ttk.Button(main_frame, text="Get Video Info", command=self.get_video_info)
        self.info_btn.grid(row=1, column=2, padx=(10, 0), pady=5)
        
        # Download path
        ttk.Label(main_frame, text="Download Path:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.path_var = tk.StringVar(value=os.path.expanduser("~/Downloads"))
        self.path_entry = ttk.Entry(path_frame, textvariable=self.path_var, width=50, font=("Arial", 9))
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        browse_btn = ttk.Button(path_frame, text="Browse", command=self.browse_directory, width=10)
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Video info frame
        info_frame = ttk.LabelFrame(main_frame, text="Video Information", padding="10")
        info_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        info_frame.columnconfigure(1, weight=1)
        
        self.info_vars = {
            'title': tk.StringVar(value="Not loaded"),
            'duration': tk.StringVar(value="Not loaded"),
            'uploader': tk.StringVar(value="Not loaded"),
            'views': tk.StringVar(value="Not loaded")
        }
        
        ttk.Label(info_frame, text="Title:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, textvariable=self.info_vars['title'], wraplength=400).grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Duration:", font=("Arial", 9, "bold")).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, textvariable=self.info_vars['duration']).grid(row=1, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Uploader:", font=("Arial", 9, "bold")).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, textvariable=self.info_vars['uploader']).grid(row=2, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(info_frame, text="Views:", font=("Arial", 9, "bold")).grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Label(info_frame, textvariable=self.info_vars['views']).grid(row=3, column=1, sticky=tk.W, pady=2)
        
        # Quality selection
        ttk.Label(main_frame, text="Select Quality:", font=("Arial", 10)).grid(row=4, column=0, sticky=tk.W, pady=10)
        
        self.quality_var = tk.StringVar(value="")
        self.quality_combo = ttk.Combobox(main_frame, textvariable=self.quality_var, state="readonly", width=50)
        self.quality_combo.grid(row=4, column=1, pady=10, padx=(10, 0), sticky=(tk.W, tk.E))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Status label
        self.status_var = tk.StringVar(value="Ready - Enter YouTube URL and click 'Get Video Info'")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, foreground="blue", font=("Arial", 9))
        status_label.grid(row=6, column=0, columnspan=3, pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=3, pady=20)
        
        self.download_btn = ttk.Button(button_frame, text="Download Video", command=self.start_download, state=tk.DISABLED)
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="Clear", command=self.clear_fields)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Exit button
        self.exit_btn = ttk.Button(button_frame, text="Exit", command=self.exit_app, style="Exit.TButton")
        self.exit_btn.pack(side=tk.LEFT, padx=5)
        
        # Configure style for exit button (optional - makes it stand out)
        style.configure('Exit.TButton', foreground='red', font=('Arial', 9, 'bold'))
    
    def browse_directory(self):
        directory = filedialog.askdirectory(initialdir=self.path_var.get())
        if directory:
            self.path_var.set(directory)
    
    def progress_hook(self, d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate')
            if total:
                downloaded = d['downloaded_bytes']
                percentage = (downloaded / total) * 100
                self.progress_var.set(percentage)
                self.status_var.set(f"Downloading: {percentage:.1f}%")
        elif d['status'] == 'finished':
            self.progress_var.set(100)
            self.status_var.set("Download completed! Finalizing...")
    
    def get_video_info(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a YouTube URL")
            return
        
        try:
            self.status_var.set("Fetching video information...")
            self.info_btn.config(state=tk.DISABLED)
            
            # Get video info and available formats
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                formats = info.get('formats', [])
                
                # Get progressive streams (video+audio combined, no ffmpeg needed)
                progressive_streams = [
                    f for f in formats 
                    if f.get('acodec') != 'none' and f.get('vcodec') != 'none'
                ]
                
                # Sort by quality (height)
                progressive_streams.sort(key=lambda x: x.get('height', 0), reverse=True)
                
                self.available_formats = progressive_streams
                
                # Update video info
                self.info_vars['title'].set(info.get('title', 'Unknown'))
                self.info_vars['duration'].set(f"{info.get('duration', 0) // 60}:{info.get('duration', 0) % 60:02d}")
                self.info_vars['uploader'].set(info.get('uploader', 'Unknown'))
                self.info_vars['views'].set(f"{info.get('view_count', 0):,}")
                
                # Update quality combo box
                quality_options = []
                for fmt in progressive_streams:
                    width = fmt.get('width', 'N/A')
                    height = fmt.get('height', 'N/A')
                    fps = fmt.get('fps', '')
                    ext = fmt.get('ext', '')
                    quality_str = f"{width}x{height}"
                    if fps:
                        quality_str += f" ({fps}fps)"
                    if ext:
                        quality_str += f" - {ext.upper()}"
                    quality_options.append(quality_str)
                
                self.quality_combo['values'] = quality_options
                if quality_options:
                    self.quality_var.set(quality_options[0])  # Set to highest quality
                    self.download_btn.config(state=tk.NORMAL)
                
                self.status_var.set(f"Found {len(quality_options)} available formats")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get video info: {str(e)}")
            self.status_var.set("Error fetching video information")
        finally:
            self.info_btn.config(state=tk.NORMAL)
    
    def download_video(self):
        try:
            url = self.url_entry.get().strip()
            if not url:
                messagebox.showerror("Error", "Please enter a YouTube URL")
                return
            
            selected_quality = self.quality_combo.current()
            if selected_quality == -1:
                messagebox.showerror("Error", "Please select a quality")
                return
            
            selected_format = self.available_formats[selected_quality]
            format_id = selected_format['format_id']
            
            download_path = self.path_var.get()
            
            ydl_opts = {
                'outtmpl': os.path.join(download_path, '%(title)s.%(ext)s'),
                'format': format_id,
                'progress_hooks': [self.progress_hook],
                'quiet': True,
            }
            
            self.status_var.set("Starting download...")
            self.download_btn.config(state=tk.DISABLED)
            self.info_btn.config(state=tk.DISABLED)
            self.exit_btn.config(state=tk.DISABLED)
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.status_var.set("Download completed successfully!")
            messagebox.showinfo("Success", f"Video downloaded to:\n{download_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Download failed: {str(e)}")
            self.status_var.set("Download failed")
        finally:
            self.download_btn.config(state=tk.NORMAL)
            self.info_btn.config(state=tk.NORMAL)
            self.exit_btn.config(state=tk.NORMAL)
            self.progress_var.set(0)
    
    def start_download(self):
        thread = Thread(target=self.download_video)
        thread.daemon = True
        thread.start()
    
    def clear_fields(self):
        self.url_entry.delete(0, tk.END)
        self.path_var.set(os.path.expanduser("~/Downloads"))
        self.quality_var.set("")
        self.quality_combo['values'] = []
        self.progress_var.set(0)
        self.status_var.set("Ready - Enter YouTube URL and click 'Get Video Info'")
        self.download_btn.config(state=tk.DISABLED)
        
        for var in self.info_vars.values():
            var.set("Not loaded")
    
    def exit_app(self):
        """Exit the application with confirmation"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit the YouTube Downloader?"):
            self.root.quit()
            self.root.destroy()
    
    def on_closing(self):
        """Handle window close button (X) click"""
        self.exit_app()

def main():
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()