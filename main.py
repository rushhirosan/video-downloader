import os
import shutil
from pathlib import Path
from typing import Dict, Optional
import yt_dlp
import argparse

# https://github.com/yt-dlp/yt-dlp?tab=readme-ov-file#video-selection

# 定数
DEFAULT_DOWNLOAD_DIR = Path.home() / 'Desktop' / 'downloaded'
SUPPORTED_EXTENSIONS = {'.mp3', '.mp4'}
SITE_URLS = {
    'y': 'https://www.youtube.com/watch?v=',
    'd': 'https://www.dailymotion.com/video/',
}


class VideoDownloader:

    def __init__(self, link_with_key: str, dl_opts: Dict, download_dir: Optional[Path] = None):
        self.link_with_key = link_with_key
        self.dl_opts = dl_opts
        self.download_dir = download_dir or DEFAULT_DOWNLOAD_DIR
        self.downloaded_files: list[Path] = []

    def download_video(self) -> bool:
        """動画をダウンロードする
        
        Returns:
            bool: ダウンロードが成功した場合True
        """
        try:
            with yt_dlp.YoutubeDL(self.dl_opts) as ydl:
                ydl.cache.remove()
                info_dict = ydl.extract_info(self.link_with_key, download=True)

                video = self._extract_video_info(info_dict)
                filename = ydl.prepare_filename(video)
                
                print(f"Downloading {filename}")
                print(f"Video duration: {video.get('duration', 'unknown')} seconds")

                # ダウンロードされたファイルを検出
                self._collect_downloaded_files()

            return self.move_downloaded_content()
        except Exception as e:
            print(f"Download failed: {e}")
            return False

    def _extract_video_info(self, info_dict: Dict) -> Dict:
        """info_dictから動画情報を抽出"""
        if 'entries' in info_dict:
            return info_dict['entries'][0]
        return info_dict

    def _collect_downloaded_files(self):
        """ダウンロードされたファイルを収集"""
        current_dir = Path.cwd()
        self.downloaded_files = [
            current_dir / f for f in os.listdir(current_dir)
            if Path(f).suffix.lower() in SUPPORTED_EXTENSIONS
        ]

    def move_downloaded_content(self) -> bool:
        """ダウンロードされたコンテンツを移動する
        
        Returns:
            bool: 移動が成功した場合True
        """
        try:
            self.download_dir.mkdir(parents=True, exist_ok=True)

            if not self.downloaded_files:
                print("No files to move")
                return True

            for file_path in self.downloaded_files:
                if file_path.exists():
                    dest_path = self.download_dir / file_path.name
                    shutil.move(str(file_path), str(dest_path))
                    print(f"Moved {file_path.name} to {self.download_dir}")
            
            return True
        except Exception as e:
            print(f"Failed to move files: {e}")
            return False


def get_download_options(format_type: str) -> Dict:
    """ダウンロードオプションを取得
    
    Args:
        format_type: 'mp3' または 'mp4'
        
    Returns:
        Dict: yt-dlpのダウンロードオプション
        
    Raises:
        ValueError: サポートされていないフォーマットの場合
    """
    base_opts = {'outtmpl': '%(title)s.%(ext)s'}
    
    if format_type == 'mp3':
        return {
            **base_opts,
            'format': 'bestaudio*[language=ja]/bestaudio[lang=ja]/bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192'
            }]
        }
    elif format_type == 'mp4':
        return {
            **base_opts,
            'format': 'bestvideo*+bestaudio*[language=ja]/best[language=ja]/best'
        }
    else:
        raise ValueError(f'Unsupported format: {format_type}')


def build_link(site: str, video_key: str) -> str:
    """動画URLを構築
    
    Args:
        site: サイト識別子 ('y' または 'd')
        video_key: 動画キー
        
    Returns:
        str: 完全な動画URL
        
    Raises:
        ValueError: サポートされていないサイトの場合
    """
    base_url = SITE_URLS.get(site)
    if not base_url:
        raise ValueError(f'Unsupported site: {site}')
    return base_url + video_key


def parse_arguments():
    """コマンドライン引数をパース"""
    parser = argparse.ArgumentParser(description='Download videos from YouTube, Dailymotion.')
    parser.add_argument('video_key', help='Video key for the platform')
    parser.add_argument('-s', '--site', choices=['y', 'd'], default='y',
                        help='Platform: y for YouTube, d for Dailymotion')
    parser.add_argument('-f', '--format', choices=['mp3', 'mp4'], default='mp3',
                        help='Download format (mp3 or mp4)')
    parser.add_argument('-d', '--download-dir', type=Path,
                        help='Download directory (default: ~/Desktop/downloaded)')
    return parser.parse_args()


def main():
    """メイン関数"""
    args = parse_arguments()

    try:
        dl_opts = get_download_options(args.format)
        link_with_key = build_link(args.site, args.video_key)
        download_dir = args.download_dir or DEFAULT_DOWNLOAD_DIR
        
        downloader = VideoDownloader(link_with_key, dl_opts, download_dir)
        success = downloader.download_video()
        
        if not success:
            print("Download process failed")
            return 1
        return 0
    except ValueError as e:
        print(f"Error: {e}")
        return 1


if __name__ == '__main__':
    exit(main())
