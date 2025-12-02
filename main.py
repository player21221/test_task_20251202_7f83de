import cv2
import numpy as np
import threading
import time
from queue import Queue
import sys

class CameraThread(threading.Thread):
    """Поток для захвата кадров с камеры"""
    def __init__(self, camera_id=0, raw_queue=None):
        super().__init__()
        self.camera_id = camera_id
        self.raw_queue = raw_queue
        self.running = True
        
    def run(self):
        cap = cv2.VideoCapture(self.camera_id)
        while self.running:
            ret, frame = cap.read()
            if ret:
                self.raw_queue.put(frame)
        cap.release()

class ProcessingThread(threading.Thread):
    """Поток для обработки кадров"""
    def __init__(self, raw_queue=None, processed_queue=None):
        super().__init__()
        self.raw_queue = raw_queue
        self.processed_queue = processed_queue
        self.running = True
        self.current_filter = "none"  # none, sharpness, brightness
        
    def run(self):
        while self.running:
            if not self.raw_queue.empty():
                frame = self.raw_queue.get()
                
                if self.current_filter == "sharpness":
                    # Фильтр резкости
                    kernel = np.array([[-1, -1, -1],
                                       [-1,  9, -1],
                                       [-1, -1, -1]])
                    processed = cv2.filter2D(frame, -1, kernel)
                    
                elif self.current_filter == "brightness":
                    # Фильтр яркости и контрастности
                    processed = cv2.convertScaleAbs(frame, alpha=1.2, beta=20)
                    
                else:  # "none"
                    processed = frame.copy()
                
                self.processed_queue.put(processed)

class DisplayThread(threading.Thread):
    """Поток для отображения кадров и обработки клавиш"""
    def __init__(self, processed_queue=None, processor=None):
        super().__init__()
        self.processed_queue = processed_queue
        self.processor = processor
        self.running = True
        
    def run(self):
        cv2.namedWindow("Camera")
        
        while self.running:
            if not self.processed_queue.empty():
                frame = self.processed_queue.get()
                cv2.imshow("Camera", frame)
            
            # Обработка клавиш
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                self.running = False
                break
            elif key == ord('1'):
                self.processor.current_filter = "none"
                print("Filter: None")
            elif key == ord('2'):
                self.processor.current_filter = "sharpness"
                print("Filter: Sharpness")
            elif key == ord('3'):
                self.processor.current_filter = "brightness"
                print("Filter: Brightness")
        
        cv2.destroyAllWindows()

def main():
    # Создаем очереди для передачи кадров между потоками
    raw_queue = Queue(maxsize=5)
    processed_queue = Queue(maxsize=5)
    
    # Создаем и запускаем поток обработки
    processor = ProcessingThread(raw_queue, processed_queue)
    processor.start()
    
    # Создаем и запускаем поток камеры
    camera = CameraThread(1, raw_queue)
    camera.start()
    
    # Создаем и запускаем поток отображения
    display = DisplayThread(processed_queue, processor)
    display.start()
    
    print("Application started")
    print("Controls:")
    print("  1 - No filter")
    print("  2 - Sharpness filter")
    print("  3 - Brightness filter")
    print("  q - Quit")
    
    # Ждем завершения потока отображения (по нажатию q)
    display.join()
    
    # Останавливаем другие потоки
    camera.running = False
    processor.running = False
    
    # Даем время на завершение
    camera.join(timeout=1.0)
    processor.join(timeout=1.0)
    
    print("Application stopped")

if __name__ == "__main__":
    main()