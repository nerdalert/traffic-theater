import { execFileSync } from 'node:child_process';

const file = process.argv[2];
if (!file) throw new Error('usage: node validate-media.js <file>');
const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', file], { encoding: 'utf8' }));
const video = probe.streams.find(stream => stream.codec_type === 'video');
const audio = probe.streams.find(stream => stream.codec_type === 'audio');
if (!video || !audio) throw new Error('media must contain video and audio');
if (video.codec_name !== 'h264' || audio.codec_name !== 'aac') throw new Error(`unexpected codecs: ${video.codec_name}/${audio.codec_name}`);
if (video.width !== 1920 || video.height !== 1080) throw new Error(`expected 1920x1080, got ${video.width}x${video.height}`);
if (Number(probe.format.duration || 0) <= 0) throw new Error('media has no positive duration');
console.log(`valid media: ${file} ${video.width}x${video.height} ${video.codec_name}/${audio.codec_name} ${probe.format.duration}s`);
