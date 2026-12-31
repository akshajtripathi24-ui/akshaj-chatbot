"""Extra features 66 to 80: exact numbers for videos, asked in different ways."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import mathengine, school, studio as S, tools, video, workshop
ASK = [
    (66, "Video file size", "600 MB", "How big is a 10 minute video at 8 Mbps?", "file size of 10:00 at 8 Mbps in MB"), (67, "Bitrate for a file size", r"0\.667 Mbps", "What bitrate do I need for a 5 minute video under 25 MB?", "bitrate to fit 5 min in 25MB"), (68, "Upload time", r"26\.7 minutes|27 min", "How long does it take to upload 2 GB at 10 Mbps?", "upload 2GB with 10 mbps"), (69, "Recording time on a card", r"2 hours 39 min", "How much video fits on a 128 GB card at 100 Mbps?", "how long can I record at 100Mbps on 128GB"),
    (70, "Frames and seconds", r"\*\*300 frames", "How many frames are in 10 seconds at 30 fps?", "10 s at 30fps in frames"), (70, "", r"1 minutes|60 seconds", "how long is 1440 frames at 24 fps"), (71, "Slow motion", r"\*\*5 times slower\*\* \(20%", "How slow is 120 fps played at 24 fps?", "slow motion 120 to 24 fps"), (72, "Timelapse timing", r"every \*\*12 seconds", "Timelapse of 2 hours into 20 seconds at 30 fps", "I want a time lapse of 2 hours in 20 seconds"), (73, "Aspect ratio and resizing", r"\*\*16:9\*\*", "What's the aspect ratio of 1280x720?", "1920 x 1080 aspect ratio"), (73, "", r"1280 . 720", "resize 1920x1080 to 1280 wide"),
    (74, "Crop for Shorts", r"606 . 1080", "How do I crop 1920x1080 for Shorts?", "crop 1920x1080 to 9:16"), (75, "Shutter speed", r"1/60", "What shutter speed should I use at 30 fps?", "best shutter speed for 30fps"), (75, "", r"1/50", "what shutter speed for 24 fps"), (76, "Adding times", r"\*\*1:36:15\*\*", "1:23:45 + 0:12:30", "what is 1:23:45 plus 12:30"), (76, "", r"\*\*2:15\*\*", "how long is it between 1:30 and 3:45"), (77, "Click-through rate", r"\*\*4%\*\*", "What is my click rate with 1,200 clicks from 30,000 impressions?", "1200 views 30000 impressions"), (77, "", r"\*\*40%\*\*", "average watch percentage: people watch 2:00 of 5:00"),
    (78, "When you reach a goal", r"150 days", "I have 250 subscribers and get 5 a day. When will I reach 1000?", "at 250 subs with 5 new subs per day, when do I hit 1000"), (79, "Title and tags check", "It fits", "Check my title: I built a robot that waters plants"), (79, "", "end may be cut off", "check my youtube title: I built a small robot that waters all of my plants every single morning"), (79, "", r"3 tags, 19 of 500.*1 is there twice", "check my tags: robot, Robot, arduino"), (80, "YouTube chapters", r"0:00 Intro\n1:20 Parts\n4:05 Building", "Make chapters from this: 1:20 Parts, 4:05 Building, 0:00 Intro", "check my chapters: 0:00 - Intro\n1:20 - Parts\n4:05 - Building"), (80, "", "at least 10 seconds", "check my chapters: 0:00 Intro, 0:05 Parts, 3:00 End")]
NOT = ["How do I make a good video?", "What is a frame rate?", "Write a script for a video about robots", "Give me title ideas for my video", "What time is it?", "Remind me at 5:30 to edit", "What is 24 + 30?", "How long is the movie Titanic?", "Make a video slideshow about space", "How many subscribers does MrBeast have?", "Tell me about slow motion", "Make a small web app that counts clicks", "What is a bitrate?", "My internet is 100 Mbps", "write a description for my robot video", "Make a 3d box 40 x 30 x 20 mm", "The game is at 7:30 and ends at 9:00", "How does YouTube work?", "Summarize this video https://youtu.be/abc", "What are good thumbnail ideas?", "The movie starts between two ads"]
EDITS = {"cut the silences out of my video": "silences", "Can you make my video vertical for Shorts?": "vertical", "add captions to my video": "captions", "remove the background noise from this clip": "denoise", "trim my video": "trim", "make this video smaller": "smaller", "join my videos together": "join", "add music to my vlog": "music", "convert my video to mp4": "to_mp4", "turn my video into a gif": "gif", "stabilize this shaky footage": "steady", "edit my video": None}


class Studio(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q): r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(r["text"] + " " + " ".join(r["steps"]), want); self.assertIsNone(mathengine.find_problem(q))

    def test_leaves_other_questions_alone(self):
        for q in NOT:
            with self.subTest(q): self.assertIsNone(S.answer(q)); self.assertIsNone(workshop.answer(q)); self.assertIsNone(school.answer(q))

    def test_shows_the_way_to_the_video_page(self):
        for q, tool in EDITS.items():
            with self.subTest(q): t = S.answer(q)["text"]; self.assertIn("/video?tool=" + tool if tool else "/video)", t)
        self.assertLessEqual({k for k, _ in S.EDIT}, set(video.TOOLS))

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(66, 81)))


if __name__ == "__main__": unittest.main(verbosity=1)
