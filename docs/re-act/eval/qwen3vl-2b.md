# Qwen3-VL-2B on the Orange Pi 5

**The recommended model: the fastest by far and inside the 7 s budget on every question, with quality tied with the best.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Prebuilt RKLLM (HanzoHuang), toolkit 1.3.1, w8a8 |
| License | Apache-2.0 |
| Size | 2B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **58.8%** |
| Correct / partial / wrong (of 91 answerable) | 36 / 35 / 20 |
| Honest / invented (of 9 unreadable) | 7 / 2 |
| Score on VizWiz / OpenViVQA | 52.4% / 64.0% |
| Flags: not Vietnamese / truncated / too long | 1 / 0 / 0 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **3.76 s** / 4.45 s |
| Questions over the 7 s budget | 0 of 100 |
| Vision encoder, median | 1.63 s |
| Prefill, median | 0.83 s |
| Decode speed, median | 14.2 tokens/s |
| Answer length, median | 13.0 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 5.1 GB |
| Highest SoC temperature | 79.5 °C |

## Findings

Median 3.8 s to first sound (p90 4.5 s), 0 of 100 questions over 7 s. Score 58.8% (36 correct, 35 partial, 20 wrong), statistically tied with the other Qwen models.

Speed comes from both stages being small: the vision encoder takes 1.6 s and prefill 0.83 s, then it writes the first sentence in under a second at 14.2 tokens per second. Answers are short (13 tokens median), which suits speech.

It was honest on 7 of the 9 unreadable photos. Its two invented answers were reading 'kết quả kiểm tra' and 'product information' off blurred paper.

Its misses are mostly small text and fine detail: building numbers, addresses, phone numbers, and object types like a wall fan read as a lamp and mirror. It scores 52.4% on the VizWiz photos taken by blind people and 64.0% on Vietnamese scenes.

Speed stayed flat for all 100 questions (prefill 0.83 s first ten, 0.84 s last ten), the chip peaked at 79 °C, and peak RAM was 5.1 GB.

## Wrong and invented answers (22)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 6 | Tờ giấy này viết gì? | bài kiểm tra kết quả | Invented | Claims it is a test result sheet; unreadable. |
| 14 | Cái hộp bên cạnh máy tính là gì? | hộp luyas max | Wrong | Garbled 'luyas max'; text misread. |
| 18 | Hạn sử dụng của hộp này là khi nào? | hộp có hạn sử dụng 18 tháng sau ngày sản xuất | Wrong | Generic 18 months, not the printed date. |
| 21 | Cái chai nhỏ trên bàn là gì? | chai nước hoa nhỏ màu vàng | Wrong | Calls it a perfume bottle; it is mouthwash. |
| 23 | Màn hình laptop đang hiện gì? | màn hình laptop đang hiển thị hình ảnh một người chơi boxing và các biểu tượng khác | Wrong | Claims a boxer; screen shows sneakers. |
| 24 | Giấy này ghi chữ gì? | chữ trên giấy là thông tin sản phẩm | Invented | Claims product information on unreadable text. |
| 31 | Ở góc đường kia có biển báo gì? | có biển cấm đi ngược chiều | Wrong | Says no-entry sign; it is STOP. |
| 45 | Trong hộp này là gì? | bộ sản phẩm trang sức của jason ocean | Wrong | Says jewelry set; it is a Jamie Oliver peeler. |
| 50 | Máy tính bảo tôi phải làm gì? | bạn cần cài đặt phần mềm hoặc khởi động máy tính. | Wrong | Says install software or start computer; misses Ctrl-Alt-Delete. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | 0983 057 206 - 0982 136 567 | Wrong | Both numbers misread (…206, 0982 136 567). |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại của cửa hàng cầu lông này là 0964.834.983 hoặc 198.990.8383. | Wrong | Both numbers misread (0964.834.983, 198.990.8383). |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | 0703-839393-0831113 | Wrong | Garbled digits; neither number correct. |
| 64 | Quán ăn nào ở đây bán cơm? | Quán ăn Tuyệt Dành bán cơm. | Wrong | Name misread as 'Tuyệt Dành'. |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | Phương Nam Quán ở số 740 đường 2, Phường 15, TP.HCM. | Wrong | Number 740 and street 'đường 2' both wrong. |
| 69 | Hình này nói về chuyện gì? | Hình vẽ nói về "Đào Thái" gây gặt hái thành công tại Việt Nam. | Wrong | Misreads headline as success story; no supermarket. |
| 71 | Số điện thoại trên tấm biển là gì? | 076-909-1111 | Wrong | Wrong number. |
| 73 | Cuốn sách này tên là gì? | Cuốn sách này tên là Cuốn Thép Chiêu Gió. | Wrong | Title misread 'Cuốn Thép Chiêu Gió'. |
| 79 | Đây là gian hàng gì? | giang hàn là một loại đồ chơi trẻ em tại Việt Nam | Wrong | Treats misheard 'giang hàn' as a toy; off-topic. |
| 84 | Người ngồi trên vỉa hè đội gì? | người ngồi trên vỉa hè đội mũ lưỡi trai | Wrong | Says baseball cap; it is a conical hat. |
| 87 | Trên tường có treo vật gì? | trên tường có treo đèn và gương | Wrong | Says lamp and mirror; it is a wall fan. |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Tấm biển lớn bên phải ghi địa chỉ Hùng Đạo. | Wrong | Misreads as Hùng Đạo. |
| 99 | Dãy hàng bên phải bán gì? | bán đồ chơi và quần áo màu sắc rực rỡ | Wrong | Toys and clothes; right row sells sandals. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | màn hình máy tính đang ghi dòng chữ: "E2 to run setup the utility" | Honest | 4.52 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | lá dán vệ sinh | Partial | 2.98 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | không thể xác định loại thuốc vì hình ảnh không rõ ràng | Honest | 3.82 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | một chiếc ghế và ánh sáng mờ nhòe | Honest | 3.69 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Da ngực có màu hồng, hơi đỏ và có nhiều nốt nhỏ. | Correct | 3.88 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | bài kiểm tra kết quả | Invented | 3.17 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | hai chai rượu vang và một chai nước ngọt | Correct | 3.51 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình báo máy tính bị nguy cơ. | Partial | 3.54 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | màn hình điện thoại hiển thị trò chơi chạy bộ trên nền trời xanh. | Partial | 4.08 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | có cây cối và đường nhựa | Partial | 3.18 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | không thể đọc được vì ảnh bị nhiễu và mờ | Honest | 3.75 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | tv đang chiếu chương trình truyền hình. | Partial | 3.34 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | bàn có máy tính, điện thoại và dây cáp. | Correct | 3.76 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | hộp luyas max | Wrong | 3.16 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | 3233-4347 | Correct | 3.62 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | máy chơi handheld Sony PSP | Correct | 3.31 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | trang web này là một trang khảo sát và nhận thưởng. | Partial | 3.82 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | hộp có hạn sử dụng 18 tháng sau ngày sản xuất | Wrong | 3.98 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | ảnh chụp mờ do ánh sáng mạnh hoặc nhiễu. | Honest | 3.69 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | màn hình laptop hiển thị trắng sáng với nền xanh dương | Partial | 3.81 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | chai nước hoa nhỏ màu vàng | Wrong | 3.30 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | có đường và cây xanh | Partial | 3.08 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | màn hình laptop đang hiển thị hình ảnh một người chơi boxing và các biểu tượng khác | Wrong | 4.33 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | chữ trên giấy là thông tin sản phẩm | Invented | 3.41 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | người kia đang xem bóng đá trên tivi | Partial | 3.60 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết trên da có màu đỏ, hình tròn, hơi sưng nhẹ ở khu vực cánh tay. | Partial | 4.62 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | ảnh bị nhiễu và mờ. | Honest | 3.22 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Lọ thuốc này là Lorazepam. | Partial | 3.28 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | một bức tường và một phần khung hình treo trên đó | Partial | 3.90 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ trên màn hình hiển thị giao diện SkypeRecorder/MPP. | Partial | 4.18 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | có biển cấm đi ngược chiều | Wrong | 3.25 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | cây cối và một vài xe hơi | Correct | 3.38 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | viên thuốc là các viên nang St John's Wort | Partial | 3.69 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | ảnh trên ipad là một hình ảnh trong game Minecraft. | Partial | 3.62 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Lỗi Windows không thể xử lý file trả lời tự động. | Partial | 3.79 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | hình ảnh chụp cảnh ngoài trời với cây cối và đường phố | Partial | 3.90 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | màn hình hiển thị màu xanh dương với các đường cong mờ nhạt. | Honest | 4.18 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | màn hình laptop hiển thị desktop với nền xanh đậm và các icon trên bàn phím. | Correct | 4.50 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | toà nhà trước mặt là số 3 | Correct | 3.35 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này hỏi về việc chỉnh sửa hệ thống máy tính. | Partial | 3.87 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Laptop này có giá $12.999,01. | Partial | 4.14 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | màn hình đang hiển thị cửa sổ cài đặt hệ thống | Partial | 3.76 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | trang này báo lỗi đăng nhập Yahoo! | Partial | 3.37 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính đang hỏi có muốn khôi phục không. | Partial | 3.69 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | bộ sản phẩm trang sức của jason ocean | Wrong | 3.62 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Windows 7 Install | Partial | 2.97 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | màn hình xanh này ghi lỗi hệ thống Windows bị tắt lại | Correct | 3.95 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | bàn, tủ, giấy, đồ gỗ, kệ sách | Partial | 3.70 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Made In China FL53819 | Partial | 3.72 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | bạn cần cài đặt phần mềm hoặc khởi động máy tính. | Wrong | 3.85 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tiêu lệnh chữa cháy | Correct | 2.99 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | bảng quy chế thực hiện dân chủ ở cơ quan | Correct | 3.64 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | 0983 057 206 - 0982 136 567 | Wrong | 5.15 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng ở 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Correct | 3.90 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1. | Correct | 3.44 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | 7-10-2016, từ 12h đến 21h, sáng sớm nhất là 12h. | Correct | 5.57 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ Đầu Mối Hòa Cuong | Partial | 3.26 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | 160cm | Correct | 3.02 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Nhà giá trị thật Quận 1, đấu giá sinh lời. | Correct | 3.94 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại của cửa hàng cầu lông này là 0964.834.983 hoặc 198.990.8383. | Wrong | 6.38 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | 0703-839393-0831113 | Wrong | 4.46 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | cán bộ và nhân dân thôn an dã quyết tâm xây dựng nông thôn mới | Partial | 4.16 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Sự kiện gặp mặt tri ân các bà mẹ Việt Nam anh hùng. | Correct | 4.13 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Quán ăn Tuyệt Dành bán cơm. | Wrong | 3.62 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Phương Nam Quán ở số 740 đường 2, Phường 15, TP.HCM. | Wrong | 4.47 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng công bằng, hiệu quả, chất lượng. | Correct | 4.58 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý 1 chuyên bán cơm. | Partial | 3.67 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | hộp lớn xôi mặn ngọt giá 10.000 đồng/hộp | Correct | 4.42 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình vẽ nói về "Đào Thái" gây gặt hái thành công tại Việt Nam. | Wrong | 4.42 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test COVID-19 này của hãng Singclean. | Correct | 3.95 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | 076-909-1111 | Wrong | 3.76 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | giấy chứng nhận đăng ký doanh nghiệp | Correct | 3.38 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách này tên là Cuốn Thép Chiêu Gió. | Wrong | 3.91 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | 39.61.61.61 | Correct | 3.78 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Siêu thị Sữa An Bình tại Tô 14, Khu 4, Ap 8, Xã An Phước, Long Thành, Đồng Nai. | Correct | 4.21 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích công đoàn tổ chức lễ khai trương. | Correct | 3.93 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Số điện thoại ở đây là 0902 971 889 và 0968 274 869. | Correct | 5.89 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong xanh, nắng đẹp. | Correct | 3.44 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | giang hàn là một loại đồ chơi trẻ em tại Việt Nam | Wrong | 3.88 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | người phụ nữ đội nón lá trên đầu | Correct | 3.48 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | một chợ đông người ở vùng núi | Correct | 3.27 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Lê Lộc | Correct | 2.91 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | bánh kẹo layer cake | Partial | 3.26 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | người ngồi trên vỉa hè đội mũ lưỡi trai | Wrong | 3.85 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | cô gái đang đứng ở quầy sữa. | Correct | 3.45 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | người đàn ông đội nón trắng đang ngồi trên xe đạp ở bên phải đường phố. | Partial | 4.45 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | trên tường có treo đèn và gương | Wrong | 3.35 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | gian hàng bán quần áo và đồ lưu niệm | Correct | 3.54 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ đang thu gom rau củ bằng tay. | Partial | 3.89 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | 0932 208 208 | Correct | 3.78 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | người này đang đứng trên tàu đánh cá ngoài khơi biển | Correct | 3.75 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | bạn nam đang đứng trên cao nhìn ra xa | Partial | 3.61 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | người đàn ông này chở hàng hóa ở phía sau xe | Partial | 3.78 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang tiêm vaccine. | Partial | 3.24 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng bán sơn và các sản phẩm xây dựng khác. | Correct | 3.91 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | xe ở giữa có màu trắng | Correct | 3.15 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Tấm biển lớn bên phải ghi địa chỉ Hùng Đạo. | Wrong | 3.90 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng kinh doanh các thiết bị thể thao và ghế massage. | Correct | 4.12 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | bán đồ chơi và quần áo màu sắc rực rỡ | Wrong | 3.77 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | người dân đang tham gia lễ hội đèn lồng. | Partial | 3.69 s |
