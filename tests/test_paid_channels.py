import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'function'))

from config import source_urls
from fetch import fetch_chs
from match import match_chs
from name_dict import paid_channel_names
from sort import sorted_by_ip_version


class PaidChannelTest(unittest.TestCase):
    def test_existing_m3u_source_supplies_all_paid_channels(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'channels.m3u'
            source.write_text(
                '#EXTM3U\n' + ''.join(
                    f'#EXTINF:-1 group-title="💰央视付费频道",{name}\n'
                    f'http://example.com/{index}.m3u8\n'
                    for index, name in enumerate(paid_channel_names)
                ),
                encoding='utf-8',
            )
            fetched = fetch_chs([str(source)])

        channels = match_chs(fetched)
        filtered = sorted_by_ip_version(channels, [], is_keey_only_white_lst=1)
        self.assertEqual(
            list(filtered['央视付费频道']),
            list(paid_channel_names),
        )
        self.assertTrue(all(filtered['央视付费频道'][name] for name in paid_channel_names))

    def test_github_source_uses_raw_url_before_proxy(self):
        raw_url = 'https://raw.githubusercontent.com/example/channels/main/live.txt'
        response = SimpleNamespace(
            text='央视付费频道,#genre#\n风云音乐,http://example.com/music.m3u8\n',
            raise_for_status=lambda: None,
        )
        with patch('fetch.requests.get', return_value=response) as get:
            fetched = fetch_chs([raw_url])

        self.assertEqual(get.call_args.args[0], raw_url)
        self.assertEqual(get.call_count, 1)
        self.assertEqual(fetched['央视付费频道']['风云音乐'], ['http://example.com/music.m3u8'])

    def test_github_source_uses_proxy_after_direct_failure(self):
        raw_url = 'https://raw.githubusercontent.com/example/channels/main/live.txt'
        response = SimpleNamespace(
            text='央视付费频道,#genre#\n央视台球,http://example.com/billiards.m3u8\n',
            raise_for_status=lambda: None,
        )
        with patch('fetch.requests.get', side_effect=[requests.ConnectionError(), response]) as get:
            fetched = fetch_chs([raw_url])

        self.assertEqual(get.call_args_list[0].args[0], raw_url)
        self.assertEqual(get.call_args_list[1].args[0], 'https://ghproxy.cfd/' + raw_url)
        self.assertEqual(fetched['央视付费频道']['央视台球'], ['http://example.com/billiards.m3u8'])

    def test_project_sources_pass_paid_category_through_whitelist(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'channels.txt'
            source.write_text(
                '本项目来源,#genre#\n'
                'CCTV-风云音乐,http://example.com/music.m3u8\n'
                '央视台球,http://example.com/billiards.m3u8\n'
                '女性时尚,http://120.76.248.139/blocked.m3u8\n'
                'CCTV-1,http://example.com/cctv1.m3u8\n',
                encoding='utf-8',
            )
            fetched = fetch_chs([str(source)])

        channels = match_chs(fetched)
        filtered = sorted_by_ip_version(channels, [], is_keey_only_white_lst=1)
        self.assertEqual(filtered['央视付费频道']['风云音乐'], ['http://example.com/music.m3u8'])
        self.assertEqual(filtered['央视付费频道']['央视台球'], ['http://example.com/billiards.m3u8'])
        self.assertFalse(filtered['央视付费频道'].get('女性时尚'))
        self.assertFalse(filtered['央视频道'].get('CCTV-1 综合'))
        self.assertFalse(any('lofx-lee/iptv-api' in url for url in source_urls))


if __name__ == '__main__':
    unittest.main()
