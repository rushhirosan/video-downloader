import os
import shutil
from pathlib import Path
import yt_dlp
import argparse

# https://github.com/yt-dlp/yt-dlp?tab=readme-ov-file#video-selection

class VideoDownloader:

    def __init__(self, link_with_key, dl_opts):
        self.link_with_key = link_with_key
        self.dl_opts = dl_opts

    def download_video(self):
        try:
            with yt_dlp.YoutubeDL(self.dl_opts) as ydl:
                ydl.cache.remove()
                info_dict = ydl.extract_info(self.link_with_key, download=True)

                if 'entries' in info_dict:
                    video = info_dict['entries'][0]
                else:
                    video = info_dict

                filename = ydl.prepare_filename(video)
                print(f"Downloading {filename}")
                print(f"Video duration: {video['duration']} seconds")

            self.move_downloaded_content()
        except Exception as e:
            print(f"Download failed: {e}")
            return False

    def move_downloaded_content(self):
        home = str(Path.home())
        dl_location = os.path.join(home, 'Desktop/downloaded')
        os.makedirs(dl_location, exist_ok=True)

        for f in os.listdir("./"):
            if os.path.splitext(f)[1] in ['.mp3', '.mp4']:
                shutil.move(f, dl_location)
                print(f"Moved {f} to {dl_location}")


def get_download_options(format):
    if format == 'mp3':
        return {
            'outtmpl': '%(title)s.%(ext)s',
            'format': 'bestaudio*[language=ja]/bestaudio[lang=ja]/bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192'
            }]
        }
    elif format == 'mp4':
        return {
            'outtmpl': '%(title)s.%(ext)s',
            'format': 'bestvideo*+bestaudio*[language=ja]/best[language=ja]/best'
        }
    else:
        raise ValueError('Unsupported format')


def build_link(site, video_key):
    link_dicts = {
        'y': 'https://www.youtube.com/watch?v=',
        'd': 'https://www.dailymotion.com/video/',
    }
    return link_dicts.get(site) + video_key



def parse_arguments():
    parser = argparse.ArgumentParser(description='Download videos from YouTube, Dailymotion.')
    parser.add_argument('video_key', help='Video key for the platform')
    parser.add_argument('-s', '--site', choices=['y', 'd'], default='y',
                        help='Platform: y for YouTube, d for Dailymotion')
    parser.add_argument('-f', '--format', choices=['mp3', 'mp4'], default='mp3',
                        help='Download format (mp3 or mp4)')
    return parser.parse_args()


def main():
    args = parse_arguments()

    try:
        dl_opts = get_download_options(args.format)
        link_with_key = build_link(args.site, args.video_key)
        downloader = VideoDownloader(link_with_key, dl_opts)
        downloader.download_video()
    except ValueError as e:
        print(e)


if __name__ == '__main__':
    main()
