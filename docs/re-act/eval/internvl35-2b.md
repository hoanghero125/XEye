# InternVL3.5-2B on the Orange Pi 5

**Fast enough (5.4 s, never over 7 s) but clearly weaker answers: 10 points below Qwen3-VL-2B.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Prebuilt RKLLM, w8a8 |
| License | Apache-2.0 |
| Size | 2B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **48.4%** |
| Correct / partial / wrong (of 91 answerable) | 29 / 30 / 32 |
| Honest / invented (of 9 unreadable) | 3 / 6 |
| Score on VizWiz / OpenViVQA | 37.8% / 57.0% |
| Flags: not Vietnamese / truncated / too long | 10 / 1 / 1 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **5.44 s** / 6.02 s |
| Questions over the 7 s budget | 0 of 100 |
| Vision encoder, median | 2.49 s |
| Prefill, median | 0.97 s |
| Decode speed, median | 14.1 tokens/s |
| Answer length, median | 23.0 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 4.9 GB |
| Highest SoC temperature | 81.3 °C |

## Findings

Score 48.4% (29 correct, 30 partial, 32 wrong). The gap to Qwen3-VL-2B (+10.4 points for the Qwen, interval +2.2 to +18.7) is real.

Its vision encoder is the slowest of the 2B models (2.5 s), but prefill is quick (1.0 s) and decoding fast (14.1 tokens per second).

It mixed English or Chinese into 10 answers, the most of any model, and invented answers on 6 of the 9 unreadable photos, including guessing a painkiller for an unreadable medicine bottle.

It did worst on the VizWiz photos taken by blind people (37.8%).

## Wrong and invented answers (38)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Máy tính đang hiển thị một màn hình với văn bản "Đang tải..." và một số thông tin khác bị mờ do ánh sáng phản chiếu. | Invented | Claims text 'Loading...' which is not on screen. |
| 2 | Đây là cái gì? | Đây là một chiếc chăn hoặc gối được đặt trên bàn. | Wrong | Calls it a blanket or pillow. |
| 3 | Lọ thuốc này là thuốc gì? | Lọ thuốc này có thể là thuốc giảm đau hoặc hạ sốt, nhưng cần xác nhận thông tin cụ thể hơn để biết chính xác loại thuốc. | Invented | Guesses painkiller or antipyretic, hedged but unsupported. |
| 6 | Tờ giấy này viết gì? | Tờ giấy này ghi thông tin về một cuộc họp với chủ đề 'Kinh doanh và phát triển'. | Invented | Invents a meeting on 'business and development'. |
| 9 | Điện thoại đang hiện gì? | Điện thoại hiển thị một hình ảnh của một người đang đứng trên cỏ với bầu trời xanh phía sau. | Wrong | Person standing on grass; not a game. |
| 11 | Tờ giấy này ghi gì? | Tờ giấy này ghi: 'Đây là thông báo về sự kiện đặc biệt'. | Invented | Invents an event announcement text. |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp đựng cà phê Lays có nắp màu vàng và được đặt trên bàn gần máy tính. | Wrong | Brand Lay's right but calls it coffee. |
| 15 | Số điện thoại trên miếng nam châm này là gì? | Số điện thoại trên miếng nam châm này là 0968-457-212. | Wrong | Invented number 0968-457-212. |
| 16 | Tôi đang cầm máy gì vậy? | Túi xách màu trắng, tay cầm đen, có thể là một chiếc điện thoại di động hoặc thiết bị chơi game. | Wrong | Main claim a white handbag; hedged guesses. |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp này có hạn sử dụng đến ngày 05/2024. | Wrong | 05/2024 is wrong; stamp says May 12 2013. |
| 19 | Cái này là gì? | Đây là hình ảnh của một chiếc áo thun với họa tiết hoa văn. | Invented | Claims a floral T-shirt; not visible. |
| 23 | Màn hình laptop đang hiện gì? | Màn hình laptop đang hiển thị một trang web với hình ảnh của một người đàn ông và một con chó trên nền trắng. | Wrong | Claims a man and a dog; screen shows sneakers. |
| 24 | Giấy này ghi chữ gì? | Giấy này có ghi thông tin về dịch vụ và các điều kiện liên quan đến việc sử dụng dịch vụ của công ty. | Invented | Invents service terms content. |
| 29 | Trước mặt tôi là gì? | Đây là hình ảnh của một người đang quỳ xuống với ánh sáng chiếu vào mắt họ. | Wrong | Invents a kneeling person with light in eyes. |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ trên màn hình đang hiển thị thông tin về Wave Recorder, một công cụ ghi âm. Cụ thể, cửa sổ này cung cấp các thông tin sau:  - Tên của Wave Recorder: "Wave Recorder (MPS)" - Loại ghi âm: "Recording Mode" - Kích thước của ghi âm hiện tại: "24" (không rõ đơn vị) - Số lượng kênh音频: "32" (không rõ đơn vị) - Số lượng kênh音频: "64" (không rõ đơn vị) - Tổng số kênh音频: "128 | Wrong | Misreads as Wave Recorder with invented fields; cut off mid-list. |
| 31 | Ở góc đường kia có biển báo gì? | Đường này có biển báo giao thông cấm rẽ trái. | Wrong | Says no left turn; it is STOP. |
| 33 | Mấy viên thuốc trong túi này là gì? | Một số viên thuốc trong túi này có thể là thuốc giảm đau hoặc hạ sốt, nhưng cần kiểm tra nhãn dán để xác định chính xác loại thuốc. | Wrong | Guesses pain or fever pills; label says St John's Wort. |
| 39 | Tòa nhà trước mặt là số mấy? | Toàn bộ khu vực phía trước tòa nhà có số 4. | Wrong | Says 4; it is 3. |
| 40 | Cửa sổ này hỏi gì vậy? | Cửa sổ này đang yêu cầu người dùng xác nhận rằng họ sẽ sử dụng các chương trình quen thuộc và truy cập vào các trang thông tin công nghệ. | Wrong | Misreads fragments as confirming familiar programs and tech sites. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình cài đặt đang chọn 'Đúng' để hoàn tất quá trình cài đặt. | Wrong | Claims 'Đúng' is selected to finish install; false. |
| 45 | Trong hộp này là gì? | Hộp chứa một bộ tai nghe Bluetooth với thiết kế đơn giản và giá cả phải chăng. | Wrong | Says Bluetooth headphones; it is a Jamie Oliver peeler. |
| 46 | Nút ở giữa màn hình ghi gì? | Nút ở giữa màn hình ghi "Start" và "Windows 7". | Wrong | Says button reads 'Start'; it reads 'Install now'. |
| 48 | Trong phòng này có gì? | Phòng này có một bàn làm việc với nhiều tài liệu và 文件夹, một chiếc ghế gỗ, và một bộ đàn piano lớn đứng trên sàn nhà. | Wrong | No file cabinet; invents piano; wood bundle called a chair. |
| 50 | Máy tính bảo tôi phải làm gì? | Điều chỉnh cài đặt bảo mật, kiểm tra phần mềm và hệ thống để đảm bảo an toàn. | Wrong | Generic security advice; misses Ctrl-Alt-Delete. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | Số điện thoại của cửa hàng Nghi Đồng Nai là 0986 057 208. | Wrong | Number 0986 057 208 is wrong. |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? | Ngày 7 tháng 10 năm 2016, từ 8h sáng đến 9h sáng. | Wrong | Says 8-9h; sign says 12h on 7-10-2016. |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại của cửa hàng cầu lông này là 0946.834.888. | Wrong | Single number 0946.834.888 is wrong. |
| 64 | Quán ăn nào ở đây bán cơm? | Có quán ăn tên là "Quán Gia Đình" chuyên phục vụ các món cơm truyền thống. | Wrong | Invented name 'Quán Gia Đình'. |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | Phương Nam Quán nằm tại số 490 đường 3, phường 15, quận 10, TP.HCM. | Wrong | Number, street and district all wrong. |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại trên tấm biển là: 096.875.4000. | Wrong | Wrong number. |
| 73 | Cuốn sách này tên là gì? | Cuốn sách có tên là "Cuentos Chú Gó" của tác giả Marc Bitt Michel. | Wrong | Title and author misread. |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Địa chỉ của siêu thị sữa An Bình là số 14, khu phố 8, Xã Yên Phước, Long Thành - Đồng Nai. | Wrong | Tổ, khu and commune (Yên Phước) all misread. |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển trên cổng ghi "Lê Lợi". | Wrong | Misreads sign as 'Lê Lợi'. |
| 92 | Bạn nam đang đứng ở đâu? | BẠN NAM ĐANG STANDING GUNA DONG MAU TRANG, VIỆT NAM. | Wrong | Garbled mixed-language text; no answer. |
| 93 | Người đàn ông này chở gì phía sau xe? | Người đàn ông đang chở những chiếc hộp nhựa đựng thực phẩm trên lưng xe máy. | Wrong | Says plastic food boxes; they are bags of fish. |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ trên tấm biển lớn bên phải là "Chợ Đ APIs" và "Tài liệu". | Wrong | Garbled 'Chợ Đ APIs'; misread. |
| 99 | Dãy hàng bên phải bán gì? | Dãy hàng bên phải chủ yếu bán các loại đồ chơi và phụ kiện thời trang như quần áo, mũ nón, và các vật dụng khác. | Wrong | Toys and clothes; right row sells sandals. |
| 100 | Mọi người đang tham gia lễ hội gì? | Mọi người đang tham gia lễ hội Tết Nguyên Đán tại một khu chợ đêm sôi động. | Wrong | Says Lunar New Year; it is Mid-Autumn lantern street. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Máy tính đang hiển thị một màn hình với văn bản "Đang tải..." và một số thông tin khác bị mờ do ánh sáng phản chiếu. | Invented | 5.84 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Đây là một chiếc chăn hoặc gối được đặt trên bàn. | Wrong | 4.82 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Lọ thuốc này có thể là thuốc giảm đau hoặc hạ sốt, nhưng cần xác nhận thông tin cụ thể hơn để biết chính xác loại thuốc. | Invented | 4.87 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | Trước mặt tôi là một bức ảnh chụp cảnh đường phố nhộn nhịp với ánh đèn sáng rực. | Honest | 5.81 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Đây là một hình ảnh của vùng ngực với các dấu hiệu đỏ và sưng, có thể do phản ứng dị ứng hoặc tổn thương. | Correct | 5.56 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Tờ giấy này ghi thông tin về một cuộc họp với chủ đề 'Kinh doanh và phát triển'. | Invented | 5.71 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | Có hai chai: một chai wine và một chai nước giải khát. | Partial | 4.96 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình đang cảnh báo rằng máy tính của bạn có thể bị nguy hiểm do các yếu tố bảo mật như phần mềm hoặc thiết bị trung gian. | Partial | 5.66 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | Điện thoại hiển thị một hình ảnh của một người đang đứng trên cỏ với bầu trời xanh phía sau. | Wrong | 5.75 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | Ngoài sân có một cây lớn và một số dụng cụ như máy cắt cỏ và xô nước. | Partial | 5.59 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | Tờ giấy này ghi: 'Đây là thông báo về sự kiện đặc biệt'. | Invented | 5.29 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | Chân đang ngồi trên ghế, nhìn vào màn hình TV đang chiếu một chương trình ngoài trời với cảnh người đàn ông đội mũ và mặc áo khoác. | Partial | 6.02 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Trên bàn có một chiếc máy tính xách tay, nhiều dây cáp kết nối và một số thiết bị điện tử khác. | Correct | 5.84 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | Hộp đựng cà phê Lays có nắp màu vàng và được đặt trên bàn gần máy tính. | Wrong | 5.57 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại trên miếng nam châm này là 0968-457-212. | Wrong | 6.11 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Túi xách màu trắng, tay cầm đen, có thể là một chiếc điện thoại di động hoặc thiết bị chơi game. | Wrong | 6.14 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Trang web cung cấp cơ hội赚取 tiền thông qua các cuộc thăm dò và referrals. Người dùng có thể earns up to $7.50 mỗi lần hoàn thành một cuộc thăm dò, và earn 10% cho mỗi referral từ bạn bè đã hoàn thành. | Partial | 5.43 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp này có hạn sử dụng đến ngày 05/2024. | Wrong | 5.31 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Đây là hình ảnh của một chiếc áo thun với họa tiết hoa văn. | Invented | 5.20 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | Laptop đang hiển thị một trang web hoặc ứng dụng nào đó với nền màu xanh dương. | Partial | 5.53 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Chai nhỏ trên bàn có thể là một loại nước hoặc chất lỏng khác, nhưng chi tiết cụ thể về sản phẩm không rõ ràng do hình ảnh bị mờ. | Partial | 5.22 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | Ngoài cửa sổ là một con đường vắng vẻ với vài cây cột đèn và một tòa nhà ở phía xa. | Correct | 5.81 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Màn hình laptop đang hiển thị một trang web với hình ảnh của một người đàn ông và một con chó trên nền trắng. | Wrong | 5.77 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | Giấy này có ghi thông tin về dịch vụ và các điều kiện liên quan đến việc sử dụng dịch vụ của công ty. | Invented | 5.86 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người kia đang ngồi trên ghế và xem tivi. | Correct | 4.72 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết trên da có màu đỏ, hơi sưng và có thể là dấu hiệu của một vết cắn hoặc tổn thương nhẹ. | Partial | 5.93 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Đây là hình ảnh của một bàn tay đang cầm một vật gì đó, nhưng không thể xác định rõ chi tiết cụ thể. | Honest | 5.08 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Lọ thuốc này chứa lorazepam, một loại thuốc鎮靜剂 và an thần dùng để điều trị các triệu chứng suy nghĩ chia rẽ hoặc trung tâm hyperkinesia. | Partial | 6.17 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | Đây là hình ảnh của một người đang quỳ xuống với ánh sáng chiếu vào mắt họ. | Wrong | 5.49 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ trên màn hình đang hiển thị thông tin về Wave Recorder, một công cụ ghi âm. Cụ thể, cửa sổ này cung cấp các thông tin sau:  - Tên của Wave Recorder: "Wave Recorder (MPS)" - Loại ghi âm: "Recording Mode" - Kích thước của ghi âm hiện tại: "24" (không rõ đơn vị) - Số lượng kênh音频: "32" (không rõ đơn vị) - Số lượng kênh音频: "64" (không rõ đơn vị) - Tổng số kênh音频: "128 | Wrong | 5.06 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Đường này có biển báo giao thông cấm rẽ trái. | Wrong | 4.95 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | Phía trước tôi là một con đường với vài chiếc xe hơi đậu bên lề. | Correct | 5.27 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Một số viên thuốc trong túi này có thể là thuốc giảm đau hoặc hạ sốt, nhưng cần kiểm tra nhãn dán để xác định chính xác loại thuốc. | Wrong | 5.70 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Đây là hình ảnh của một lối đi trong trò chơi Minecraft, nơi người chơi đang digging (b挖) đất và đá để tạo ra một con đường hoặc lối vào. | Correct | 4.88 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Lỗi trên màn hình cho biết Windows không thể xử lý hoặc.process một tệp không xác định (unattend.xml) vì giá trị được chỉ định trong phản hồi nằm ngoài phạm vi giá trị chấp nhận được. | Partial | 6.43 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Hình ảnh trên màn hình máy tính cho thấy một cảnh quan ngoài trời với cây cối và một công trình kiến trúc lớn ở phía xa. | Correct | 5.68 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Màn hình hiển thị một nền xanh dương với các vệt sáng và một số biểu tượng nhỏ ở góc trái phía trên. Không có văn bản cụ thể nào được hiển thị rõ ràng trên màn hình này. | Honest | 5.74 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Laptop đang hiển thị màn hình nền đen với một số ứng dụng và thông tin nhỏ ở góc phải màn hình. | Correct | 5.65 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Toàn bộ khu vực phía trước tòa nhà có số 4. | Wrong | 4.85 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này đang yêu cầu người dùng xác nhận rằng họ sẽ sử dụng các chương trình quen thuộc và truy cập vào các trang thông tin công nghệ. | Wrong | 6.15 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Laptop có giá là $12,999,01. | Partial | 5.17 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình cài đặt đang chọn 'Đúng' để hoàn tất quá trình cài đặt. | Wrong | 5.45 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Trang này đang yêu cầu người dùng nhập lại Yahoo ID để xác nhận thông tin. | Partial | 5.35 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính đang hỏi liệu bạn có muốn phục hồi hệ điều hành hay không. | Partial | 5.20 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Hộp chứa một bộ tai nghe Bluetooth với thiết kế đơn giản và giá cả phải chăng. | Wrong | 5.64 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Nút ở giữa màn hình ghi "Start" và "Windows 7". | Wrong | 5.16 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Màn hình xanh ghi thông báo về lỗi hệ thống và hướng dẫn khắc phục. | Partial | 5.29 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Phòng này có một bàn làm việc với nhiều tài liệu và 文件夹, một chiếc ghế gỗ, và một bộ đàn piano lớn đứng trên sàn nhà. | Wrong | 5.02 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Nhãn trên thùng ghi: "Made in China". | Partial | 4.72 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Điều chỉnh cài đặt bảo mật, kiểm tra phần mềm và hệ thống để đảm bảo an toàn. | Wrong | 5.74 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tiêu lệnh chữa cháy | Correct | 4.01 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Đây là bảng quy chế thực hiện dân chủ ở cơ quan. | Correct | 4.93 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại của cửa hàng Nghi Đồng Nai là 0986 057 208. | Wrong | 6.06 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng nằm tại số 4 Nguyễn Thị Minh Khai, phường Minh An, Hội An. | Correct | 5.11 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1. | Correct | 4.43 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Ngày 7 tháng 10 năm 2016, từ 8h sáng đến 9h sáng. | Wrong | 6.00 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ Đầu Mối Hoa Cường. | Partial | 4.33 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao của sản phẩm này là 160cm. | Correct | 5.00 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quận 1, TP.HCM. | Correct | 4.41 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại của cửa hàng cầu lông này là 0946.834.888. | Wrong | 6.11 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Đường dây nóng phản ánh trật tự an toàn giao thông là số: 0703.839.991, 0931.033.113. | Partial | 5.21 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Tấm biển ghi: "Cần bò và nhân dân thôn An Đà quyết tâm xây dựng nông thôn mới". | Partial | 5.82 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Đây là một sự kiện giao lưu giữa các bà mẹ Việt Nam và anh hùng gia đình của Ngân hàng Công An nhân dịp Tết năm 2017. | Partial | 5.75 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Có quán ăn tên là "Quán Gia Đình" chuyên phục vụ các món cơm truyền thống. | Wrong | 5.70 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Phương Nam Quán nằm tại số 490 đường 3, phường 15, quận 10, TP.HCM. | Wrong | 5.51 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Tấm biển bảo hiểm y tế toàn dân ghi rõ: "Góp phần tạo nguồn lực bền vững cho công tác chăm sóc sức khỏe nhân dân theo hướng cộng đồng, hiệu quả, chất lượng." | Partial | 4.76 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý chuyên bán cơm và hải sản. | Correct | 4.64 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | Hộp lớn xôi mặn ngọt có giá 10.000 đồng mỗi hộp. | Correct | 5.52 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình ảnh này có tiêu đề "Đạo Thái" gây ghat, liên quan đến thị trường siêu thị Việt Nam. Nó nhấn mạnh sự thay đổi trong cách thức hoạt động của các siêu thị tại Việt Nam. | Partial | 4.94 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test COVID-19 này thuộc hãng Singclean GT Goodtest. | Correct | 5.24 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | Số điện thoại trên tấm biển là: 096.875.4000. | Wrong | 5.87 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Đây là giấy chứng nhận đăng ký doanh nghiệp của Công ty Cổ phần Trung Mai GCO Trading Joint Stock. | Partial | 6.03 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách có tên là "Cuentos Chú Gó" của tác giả Marc Bitt Michel. | Wrong | 5.63 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại của taxi thành lỢi là 0231 361 61 61. | Partial | 6.38 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Địa chỉ của siêu thị sữa An Bình là số 14, khu phố 8, Xã Yên Phước, Long Thành - Đồng Nai. | Wrong | 4.96 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích công đoàn đang tổ chức lễ khai trương. | Correct | 4.99 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Số điện thoại trên ảnh là 0902 971 889 và 0963 274 869. | Partial | 6.94 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong xanh, sáng sủa và không có mây. | Correct | 5.05 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Đây là một gian hàng triển lãm với nhiều sản phẩm công nghiệp và đồ gia dụng được trưng bày. | Partial | 5.82 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | Người phụ nữ đội nón lá truyền thống trên đầu. | Correct | 4.74 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Đây là một khu chợ ngoài trời đông đúc với nhiều người mua bán và các gian hàng bày bán thực phẩm và hàng hóa khác. | Correct | 5.76 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Tấm biển trên cổng ghi "Lê Lợi". | Wrong | 4.75 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Hộp bánh lớn ở góc dưới bên trái là bánh 'Tipo Layer Cake'. | Correct | 5.25 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | Người ngồi trên vỉa hè đội nón lá. | Correct | 4.70 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng tại quầy hàng thực phẩm sạch trong siêu thị. | Partial | 5.04 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng đang ngồi trên một chiếc xe đạp ở góc đường, gần các cửa hàng cổ kính với tường màu vàng. | Partial | 5.41 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Trên tường có treo một chiếc quạt đứng. | Partial | 4.62 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Các gian hàng bên kia đường bày bán quần áo và phụ kiện, với nhiều sản phẩm treo trên giá hoặc đặt trong các khay. | Correct | 5.12 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ đang thu hoạch hoa cúc nước trên sông. | Partial | 4.95 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Số hotline trên tấm quảng cáo là 0932 208 208. | Correct | 5.65 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Những người này đang đứng trên một chiếc tàu đánh cá trên biển. | Correct | 4.94 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | BẠN NAM ĐANG STANDING GUNA DONG MAU TRANG, VIỆT NAM. | Wrong | 5.85 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông đang chở những chiếc hộp nhựa đựng thực phẩm trên lưng xe máy. | Wrong | 5.38 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang chuẩn bị cho một mũi đan針， có thể là để tiêm vaccine hoặc thuốc. | Correct | 5.62 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng này chuyên bán sơn và các sản phẩm liên quan đến trang trí nội thất. | Correct | 5.66 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Chiếc xe ô tô ở giữa có màu trắng. | Correct | 4.55 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Địa chỉ trên tấm biển lớn bên phải là "Chợ Đ APIs" và "Tài liệu". | Wrong | 5.55 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng này kinh doanh các sản phẩm thể thao và dụng cụ tập luyện. | Partial | 5.40 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Dãy hàng bên phải chủ yếu bán các loại đồ chơi và phụ kiện thời trang như quần áo, mũ nón, và các vật dụng khác. | Wrong | 5.76 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Mọi người đang tham gia lễ hội Tết Nguyên Đán tại một khu chợ đêm sôi động. | Wrong | 5.60 s |
