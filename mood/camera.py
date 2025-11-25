import cv2

class VideoCamera(object):
    def __init__(self):
        # Using OpenCV to capture from device 0. If you have trouble capturing
        # from a webcam, comment the line below out and use a video file
        # instead.
        self.video = cv2.VideoCapture(0)
        
        # Check if camera opened successfully
        if not self.video.isOpened():
            raise RuntimeError(
                "Could not access webcam. Please ensure:\n"
                "1. Your webcam is connected and not in use by another application\n"
                "2. You have granted camera permissions to this application\n"
                "3. The camera device index (0) is correct for your system"
            )
    
    def __del__(self):
        self.video.release()
    
    def get_frame(self):
        success, image = self.video.read()
        if not success:
            return None
        # We are using Motion JPEG, but OpenCV defaults to capture raw images,
        # so we must encode it into JPEG in order to correctly display the
        # video stream.
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()

    def get_raw_frame(self):
        success, image = self.video.read()
        if not success:
            return None
        return image
