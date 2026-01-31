import cv2
import numpy as np
import json
import sys
from pathlib import Path
import pytesseract
from collections import Counter

class VideoAnalyzer:
    def __init__(self, video_path, sample_rate=30):
        self.video_path = video_path
        self.sample_rate = sample_rate
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = self.total_frames / self.fps if self.fps > 0 else 0
        
    def detect_shot_cuts(self, threshold=30.0):
        cuts = []
        prev_frame = None
        frame_idx = 0
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            if frame_idx % self.sample_rate == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                if prev_frame is not None:
                    diff = cv2.absdiff(prev_frame, gray)
                    mean_diff = np.mean(diff)
                    
                    if mean_diff > threshold:
                        cuts.append(frame_idx)
                
                prev_frame = gray
            
            frame_idx += 1
        
        return len(cuts)
    
    def analyze_motion(self):
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        ret, first_frame = self.cap.read()
        if not ret:
            return 0.0
        
        prev_gray = cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY)
        motion_scores = []
        frame_idx = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if frame_idx % self.sample_rate == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                flow = cv2.calcOpticalFlowFarneback(
                    prev_gray, gray, None,
                    0.5, 3, 15, 3, 5, 1.2, 0
                )
                
                magnitude, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                avg_motion = np.mean(magnitude)
                motion_scores.append(avg_motion)
                
                prev_gray = gray
            
            frame_idx += 1
        
        return float(np.mean(motion_scores)) if motion_scores else 0.0
    
    def detect_text(self):
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        frames_with_text = 0
        total_sampled = 0
        detected_words = []
        
        frame_idx = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if frame_idx % (self.sample_rate * 3) == 0:
                total_sampled += 1
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                text = pytesseract.image_to_string(gray)
                
                if text.strip():
                    frames_with_text += 1
                    words = [w.strip().lower() for w in text.split() if len(w.strip()) > 3]
                    detected_words.extend(words)
            
            frame_idx += 1
        
        text_ratio = frames_with_text / total_sampled if total_sampled > 0 else 0.0
        
        word_counts = Counter(detected_words)
        top_keywords = [word for word, _ in word_counts.most_common(5)]
        
        return text_ratio, top_keywords
    
    def detect_objects_and_people(self):
        try:
            net = cv2.dnn.readNet("yolov3.weights", "yolov3.cfg")
            with open("coco.names", "r") as f:
                classes = [line.strip() for line in f.readlines()]
        except:
            print("Warning: YOLO files not found. Skipping object detection.")
            return 0.0, 0, 0
        
        layer_names = net.getLayerNames()
        output_layers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers()]
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        person_count = 0
        object_count = 0
        frame_idx = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if frame_idx % (self.sample_rate * 5) == 0:
                height, width = frame.shape[:2]
                
                blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
                net.setInput(blob)
                outs = net.forward(output_layers)
                
                for out in outs:
                    for detection in out:
                        scores = detection[5:]
                        class_id = np.argmax(scores)
                        confidence = scores[class_id]
                        
                        if confidence > 0.5:
                            if classes[class_id] == "person":
                                person_count += 1
                            else:
                                object_count += 1
            
            frame_idx += 1
        
        total = person_count + object_count
        person_ratio = person_count / total if total > 0 else 0.0
        
        return person_ratio, person_count, object_count
    
    def analyze(self):
        print(f"Analyzing video: {self.video_path}")
        print(f"Duration: {self.duration:.2f}s | Frames: {self.total_frames} | FPS: {self.fps:.2f}")
        
        results = {
            "video_path": str(self.video_path),
            "duration": float(round(self.duration, 2)),
            "total_frames": int(self.total_frames),
            "fps": float(round(self.fps, 2))
        }
        
        print("\nDetecting shot cuts...")
        cut_count = self.detect_shot_cuts()
        results["shot_cuts"] = cut_count
        print(f"Found {cut_count} shot cuts")
        
        print("\nAnalyzing motion...")
        avg_motion = self.analyze_motion()
        results["average_motion"] = float(round(avg_motion, 4))
        print(f"Average motion score: {avg_motion:.4f}")
        
        print("\nDetecting text...")
        text_ratio, keywords = self.detect_text()
        results["text_present_ratio"] = float(round(text_ratio, 4))
        results["detected_keywords"] = keywords
        print(f"Text presence ratio: {text_ratio:.4f}")
        print(f"Keywords: {keywords}")
        
        print("\nDetecting objects and people...")
        person_ratio, people, objects = self.detect_objects_and_people()
        results["person_vs_object_ratio"] = float(round(person_ratio, 4))
        results["people_detected"] = people
        results["objects_detected"] = objects
        print(f"Person ratio: {person_ratio:.4f} ({people} people, {objects} objects)")
        
        self.cap.release()
        
        return results

def main():
    if len(sys.argv) < 2:
        print("Usage: python video_analyzer.py <video_path>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    
    if not Path(video_path).exists():
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
    
    analyzer = VideoAnalyzer(video_path)
    results = analyzer.analyze()
    
    output_file = Path(video_path).stem + "_analysis.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: {output_file}")
    print("\nFull Results:")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
