import cv2
import numpy as np
import time

def apply_filter(image, ftype):
    """Apply a filter to the image based on the filter type."""
    img = image.copy()
    if ftype == "red_tint":
        # Keep only red channel
        img[:, :, 0] = 0  # Blue
        img[:, :, 1] = 0  # Green
    elif ftype == "green_tint":
        # Keep only green channel
        img[:, :, 0] = 0  # Blue
        img[:, :, 2] = 0  # Red
    elif ftype == "blue_tint":
        # Keep only blue channel
        img[:, :, 1] = 0  # Green
        img[:, :, 2] = 0  # Red
    elif ftype == "sobel":
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        sobel = cv2.magnitude(sobelx, sobely)
        sobel = np.uint8(np.clip(sobel, 0, 255))
        img = cv2.cvtColor(sobel, cv2.COLOR_GRAY2BGR)
    elif ftype == "canny":
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        img = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    elif ftype == "cartoon":
        # Smooth image
        smooth = cv2.bilateralFilter(image, 9, 300, 300)
        # Create edge mask
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 7)
        edges = cv2.adaptiveThreshold(gray, 255,
                                     cv2.ADAPTIVE_THRESH_MEAN_C,
                                     cv2.THRESH_BINARY, 9, 2)
        # Combine
        img = cv2.bitwise_and(smooth, smooth, mask=edges)
    return img

def main():
    # Try different camera indices
    camera_index = 0
    cap = None

    print("Initializing camera...")

    # Try different indices
    for idx in [0, 1, 2]:
        print(f"Trying camera index {idx}...")
        cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, test_frame = cap.read()
            if ret and test_frame is not None:
                camera_index = idx
                print(f"✓ Camera found at index {idx}")
                break
            else:
                cap.release()
                cap = None
        else:
            if cap:
                cap.release()

    # If still not opened, try without backend
    if not cap or not cap.isOpened():
        print("Trying without backend specification...")
        cap = cv2.VideoCapture(0)

    if not cap or not cap.isOpened():
        print("ERROR: Cannot open camera!")
        print("\nTroubleshooting:")
        print("1. Make sure camera is connected")
        print("2. Close other apps using camera (Zoom, Teams, etc.)")
        print("3. Check Windows Camera Privacy Settings")
        return

    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    ftype = "original"
    last_key_time = time.time()

    print("\n" + "="*60)
    print("CAMERA FILTER APPLICATION - KEYBOARD TEST")
    print("="*60)
    print("\nIMPORTANT: Click on the camera window FIRST to make it active!")
    print("Then press these keys:")
    print("  r = Red tint")
    print("  g = Green tint")
    print("  b = Blue tint")
    print("  s = Sobel edges")
    print("  c = Canny edges")
    print("  t = Cartoon effect")
    print("  o = Original (no filter)")
    print("  q = Quit")
    print("="*60)
    print("\nWaiting for input... Press any key to start.")

    # Initial wait for user
    cv2.waitKey(1000)

    while True:
        ret, frame = cap.read()

        if not ret:
            print("Failed to capture frame")
            break

        # Mirror effect (more natural for self-view)
        frame = cv2.flip(frame, 1)

        # Apply current filter
        if ftype == "original":
            out = frame
        else:
            out = apply_filter(frame, ftype)

        # Add keyboard status message
        cv2.putText(out, f"ACTIVE FILTER: {ftype.upper()}", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # Add key press instructions
        cv2.putText(out, "r=Red  g=Green  b=Blue  s=Sobel", (20, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
        cv2.putText(out, "c=Canny  t=Cartoon  o=Original  q=Quit", (20, 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)

        # Show key press feedback area
        cv2.putText(out, "Last key pressed:", (20, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Create a visual indicator for key presses
        if time.time() - last_key_time < 0.5:  # Show feedback for 0.5 seconds
            cv2.putText(out, "KEY PRESSED!", (180, 150),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        # Display FPS
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps > 0:
            cv2.putText(out, f"FPS: {int(fps)}", (500, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Add border to make window more prominent
        cv2.rectangle(out, (0, 0), (639, 479), (0, 255, 255), 3)

        # Show the image
        cv2.imshow("Camera Filter - CLICK HERE FIRST THEN PRESS KEYS", out)

        # Check for key press with longer wait time
        key = cv2.waitKey(10) & 0xFF

        if key != 255:  # A key was pressed
            last_key_time = time.time()
            print(f"\nKey pressed: {chr(key)}")

            if key == ord('r'):
                ftype = "red_tint"
                print("✓ Activated: RED TINT FILTER")
            elif key == ord('g'):
                ftype = "green_tint"
                print("✓ Activated: GREEN TINT FILTER")
            elif key == ord('b'):
                ftype = "blue_tint"
                print("✓ Activated: BLUE TINT FILTER")
            elif key == ord('s'):
                ftype = "sobel"
                print("✓ Activated: SOBEL EDGE DETECTION")
            elif key == ord('c'):
                ftype = "canny"
                print("✓ Activated: CANNY EDGE DETECTION")
            elif key == ord('t'):
                ftype = "cartoon"
                print("✓ Activated: CARTOON EFFECT")
            elif key == ord('o'):
                ftype = "original"
                print("✓ Activated: ORIGINAL (NO FILTER)")
            elif key == ord('q'):
                print("\nQuitting application...")
                break
            else:
                print(f"Unknown key: {chr(key)}. Valid keys: r, g, b, s, c, t, o, q")

        # Small delay to prevent CPU overuse
        time.sleep(0.01)

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("Application closed.")

if __name__ == "__main__":
    main()