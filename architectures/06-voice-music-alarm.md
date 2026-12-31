# 06 — Giọng nói, tìm kiếm, nhạc, báo thức

## Mục tiêu

Cho robot làm trợ lý thật: nghe/nói tiếng Việt, trả lời câu khó bằng tìm kiếm, đặt lịch, mở nhạc và tự tắt đúng hẹn.

Nguyên tắc: **Hub là não, bot là tay chân.** DeepSeek được cấp tool; bot chỉ thực thi lệnh cụ thể.

## Bước 1 — Voice pipeline

```text
Mic INMP441 → PCM/VAD trên bot → Hub Faster-Whisper (base/small)
→ DeepSeek → edge-tts/Piper → PCM/MP3 về bot → MAX98357A + loa
```

- [ ] VAD xác định hết câu; khóa motor khi đang nghe/nói.
- [ ] Chống hú: giảm/pause phát khi thu âm (ducking), test tiếng motor không lấn mic.
- [ ] Khi user nói chen vào lúc nhạc đang phát: tạm pause nhạc, xử lý xong phát tiếp nếu còn hẹn.

## Bước 2 — Tool-calling cho DeepSeek

Tool tối thiểu ở Hub:

```text
web_search(query)          tìm tin mới nhất, thời tiết, giá
set_alarm(time,label)      cancel_alarm(id)      set_timer(minutes)
play_music(query,duration) stop_music()          set_volume(level)
move(direction)            stop()
```

Luồng quyết định:

```text
Câu thường        → trả lời thẳng kèm facts
Câu cần dữ liệu mới → web_search → DeepSeek tổng hợp gọn, nêu nguồn, không bịa
Lệnh hành động    → gọi tool → Hub lưu trạng thái → gửi lệnh xuống bot → bot ack
```

## Bước 3 — Báo thức & hẹn giờ

- [ ] Nguồn sự thật ở Hub DB `alarms(device_uuid, time, label, enabled)`.
- [ ] Bot lưu bản sao NVS + RTC DS3231 nên mất Wi-Fi vẫn reo.
- [ ] Hẹn tắt nhạc bằng countdown local trên bot.
- [ ] Không tắt trong 2 phút → tự tắt, báo `alarm_missed` về Hub.

## Bước 4 — Nhạc

```text
User yêu cầu → Hub tìm bài hợp lệ → transcode MP3/AAC ~128kbps
→ cache/stream HTTPS về bot → Helix decode → I2S ra loa
```

- [ ] Chỉ dùng nhạc có quyền: user cung cấp, không bản quyền, hoặc API có license.
- [ ] Không tự rip YouTube hàng loạt.
- [ ] Mất mạng giữa bài: phát phần buffer đã tải rồi dừng mềm/fade-out.

## Bước 5 — Test mẫu

```text
[ ] “Đặt báo thức 6h sáng mai” → reo đúng khi tắt Wi-Fi
[ ] “Mở nhạc nhẹ 20 phút rồi tắt” → fade-out đúng hẹn
[ ] “Hôm nay Hà Nội có mưa không?” → gọi search, trả lời kèm nguồn
[ ] Câu hỏi không có dữ liệu → DeepSeek nói không chắc, không bịa
```

## Đầu ra

- Voice chat 1 lượt đi trọn.
- 3 tool dùng thật: alarm, music, search.

## Gate qua bước 07

```text
[ ] Báo thức chạy offline
[ ] Nhạc tự tắt theo hẹn
[ ] Câu hỏi mới nhất đi qua search, không bịa
```
