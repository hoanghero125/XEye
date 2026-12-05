# InternVL3.5-4B on the Orange Pi 5

**Too slow for the device (11.2 s median, every question over budget) and no better than its 2B sibling.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Prebuilt RKLLM, w8a8 |
| License | Apache-2.0 |
| Size | 4B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **47.3%** |
| Correct / partial / wrong (of 91 answerable) | 28 / 30 / 33 |
| Honest / invented (of 9 unreadable) | 1 / 8 |
| Score on VizWiz / OpenViVQA | 40.2% / 53.0% |
| Flags: not Vietnamese / truncated / too long | 6 / 1 / 1 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **11.16 s** / 12.39 s |
| Questions over the 7 s budget | 100 of 100 |
| Vision encoder, median | 5.35 s |
| Prefill, median | 2.47 s |
| Decode speed, median | 6.5 tokens/s |
| Answer length, median | 25.0 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 7.0 GB |
| Highest SoC temperature | 82.2 °C |

## Findings

Score 47.3% (28 correct, 30 partial, 33 wrong) and 11.2 s median to first sound. The vision encoder alone takes 5.3 s.

This build's vision encoder is the bottleneck at 5.3 s, more than twice the others. Decoding at 6.5 tokens per second also leaves gaps of up to 2.1 s between spoken sentences (p90).

It invented answers on 8 of the 9 unreadable photos, the worst of all seven models, and mixed other languages into 6 answers.

## Wrong and invented answers (41)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình máy tính đang hiển thị dòng chữ "Đang tải phần mềm..." | Invented | Claims screen says 'loading software'; not readable. |
| 2 | Đây là cái gì? | Đây là một chiếc nón bảo hiểm. | Wrong | Calls it a helmet. |
| 3 | Lọ thuốc này là thuốc gì? | Lọ thuốc này có thể là thuốc giảm đau hoặc thuốc hạ nhiệt, nhưng cần thông tin chi tiết hơn để xác định chính xác loại thuốc. | Invented | Guesses painkiller or fever reducer without readable label. |
| 4 | Trước mặt tôi có gì? | Có một chiếc xe máy đang chạy trước mặt. | Invented | Claims a moving motorbike ahead; nothing like that visible. |
| 6 | Tờ giấy này viết gì? | Tờ giấy này có nội dung liên quan đến việc sử dụng điện thoại di động và các dịch vụ liên quan. Nội dung cụ thể bao gồm: "điện thoại di động - 408 B", cùng với một số thông tin khác không rõ ràng do hình ảnh bị mờ. | Invented | Invents mobile phone content and '408 B'. |
| 9 | Điện thoại đang hiện gì? | Điện thoại đang hiển thị một hình ảnh với cảnh đồng quê và một người đứng ở phía xa. | Wrong | Countryside with a person; misses the game. |
| 11 | Tờ giấy này ghi gì? | Tờ giấy có dòng chữ "Bí mật" và một số thông tin khác không rõ ràng do chất lượng hình ảnh. | Invented | Reads 'Bí mật' from unreadable paper. |
| 12 | Ti vi đang chiếu chương trình gì? | TV đang chiếu một chương trình thể thao, có vẻ là bóng đá. | Wrong | Claims football/sports. |
| 14 | Cái hộp bên cạnh máy tính là gì? | Đây là một hộp sữa chua uống có nhãn hiệu "Cô Gái Hà Lan". | Wrong | Claims Dutch Lady yogurt drink. |
| 15 | Số điện thoại trên miếng nam châm này là gì? | Số điện thoại trên miến nam châm là: 0987654321. | Wrong | Invented number 0987654321. |
| 16 | Tôi đang cầm máy gì vậy? | Tôi đang cầm một chiếc điện thoại di động. | Wrong | Calls it a mobile phone. |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp có hạn sử dụng là vào ngày 09/05/2024. | Wrong | 09/05/2024 is wrong. |
| 19 | Cái này là gì? | Đây có thể là hình ảnh của một quả cầu hoặc vật thể tròn trong bóng tối với ánh sáng chiếu vào từ bên ngoài. | Invented | Guesses a sphere or round object; nothing identifiable. |
| 24 | Giấy này ghi chữ gì? | Giấy này có nội dung liên quan đến thông tin cá nhân và tài khoản ngân hàng. | Invented | Claims personal and bank account information. |
| 25 | Người kia đang làm gì? | Người kia đang ngồi trước tivi và chơi game trên máy tính. | Wrong | Claims playing games on a computer; he is watching TV. |
| 27 | Đây là đâu? | Đây là hình ảnh của một chiếc đèn lồng truyền thống ở Việt Nam. Đèn lồng thường được làm bằng giấy hoặc vải và có nhiều màu sắc khác nhau. Chúng thường được sử dụng trong các dịp lễ hội như Tết Nguyên Đán, Mid-Autumn Festival, hay các sự kiện văn hóa khác. | Invented | Confidently claims a Vietnamese lantern and festival context. |
| 29 | Trước mặt tôi là gì? | Đây là hình ảnh một người đang nhìn vào màn hình điện thoại hoặc máy tính bảng. | Wrong | Invents a person looking at a phone or tablet. |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ trên màn hình báo về chương trình "Sound Recorder" đang hoạt động với các tùy chọn như "Start Recording", "Stop Recording", và "Exit". Ngoài ra còn có các tùy chọn để điều chỉnh độ phân giải của đĩa lưu trữ âm thanh. | Wrong | Calls it Sound Recorder with invented buttons. |
| 31 | Ở góc đường kia có biển báo gì? | Ở góc đường kia có một biển báo cấm đi ngược chiều. | Wrong | Says no-entry sign; it is STOP. |
| 33 | Mấy viên thuốc trong túi này là gì? | Đây là viên thuốc giảm đau, có thể là paracetamol hoặc ibuprofen. | Wrong | Guesses paracetamol or ibuprofen. |
| 39 | Tòa nhà trước mặt là số mấy? | Toà nhà trước mặt có số 405. | Wrong | Says 405; it is 3. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình đang chọn phần "Tính năng" trong quá trình cài đặt hệ điều hành Windows 7. | Wrong | Says 'features' is being selected; it is the Windows 7 edition list (Starter highlighted). |
| 45 | Trong hộp này là gì? | Hộp này chứa kính mát. | Wrong | Says sunglasses; it is a Jamie Oliver peeler. |
| 50 | Máy tính bảo tôi phải làm gì? | Để sử dụng máy tính Windows, bạn cần thực hiện các bước sau:  1. **Nhập thông tin cá nhân**: Nhập tên và địa chỉ email của bạn. 2. **Chọn ngôn ngữ và khu vực**: Chọn ngôn ngữ và khu vực phù hợp với quốc gia hoặc vùng miền của bạn. 3. **Nhấn nút "Tiếp" (Next)**: Sau khi nhập đầy đủ thông tin, nhấn vào nút "Tiếp". 4. **Điều chỉnh cài đặt**: theo hướng dẫn trên màn hình để hoàn tất việc cài đặt hệ điều hành.  Hãy | Wrong | Invents setup steps; misses Ctrl-Alt-Delete; cut off mid-sentence. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | Số điện thoại của cửa hàng Nghị Đồng Nai là: 0985 072 658. | Wrong | Number 0985 072 658 is wrong; neither real number given. |
| 59 | Quảng cáo này nói nhà ở đâu? | Quảng cáo này quảng bá cho một dự án bất động sản có tên là "Nhà Giá Trị Thất Quán 1". Tuy nhiên, địa điểm cụ thể của dự án không được đề cập trong hình ảnh. | Wrong | Misreads 'Quận 1' and says location isn't given. |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại của cửa hàng cầu lông này là: 0859 803833 - 0946 834 888. | Wrong | Both numbers wrong (0859 803833, 0946 834 888). |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Số đường dây nóng phản ánh trật tự an toàn giao thông là: 0703. 633. 938 - 0931. 053. 113. | Wrong | Both numbers misread (633.938, 053). |
| 64 | Quán ăn nào ở đây bán cơm? | Ở đây có quán ăn "Cơm Bánh Chưng" nằm trên đường Nguyễn Văn Thụt. | Wrong | Invented name and street. |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | Địa chỉ của Phương Nam Quán là số 32, Phường 10, Quận Bình Thạnh, Thành phố Hồ Chí Minh. | Wrong | Entirely wrong address in Bình Thạnh. |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại trên tấm biển là: 0974.865.888 - 0912.865.888 | Wrong | Two invented numbers. |
| 73 | Cuốn sách này tên là gì? | Cuốn sách có tên là "Cuốn Thẻ Chiều Giữa". | Wrong | Title misread 'Cuốn Thẻ Chiều Giữa'. |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại của taxi Thành Lợi là 0981 361 611. | Wrong | Wrong number. |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Siêu thị Sữa An Bình nằm tại địa chỉ: ĐC: T4 - Khu 4, Ấp 8, Xã Phú Cường, Long Thành - Đồng Nai. | Wrong | Both key facts wrong (T4, Phú Cường). |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển trên cổng ghi dòng chữ "Lô Lô". | Wrong | Misreads sign as 'Lô Lô'. |
| 84 | Người ngồi trên vỉa hè đội gì? | Người ngồi trên vỉa hè đội một chiếc mũ bảo hiểm màu đen. | Wrong | Says black helmet; it is a conical hat. |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Người đàn ông đội nón trắng đang ngồi trên xe máy bên phải của con đường trong bức ảnh này. Con đường có vẻ là một khu phố cổ với những ngôi nhà màu vàng đặc trưng, và người đàn ông ngồi gần lề đường, ngay cạnh các cửa hàng và quán ăn nhỏ. | Wrong | Says motorbike; he sits in a cyclo. |
| 93 | Người đàn ông này chở gì phía sau xe? | Người đàn ông đang chở một số túi nhựa đựng đồ ăn hoặc thức uống phía sau xe máy. | Wrong | Says bags of food or drink; they hold fish. |
| 95 | Cửa hàng này bán mặt hàng gì? | Cửa hàng này bán các sản phẩm bột giặt và nước xả vải. | Wrong | Says detergent and fabric softener; it is paint. |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Tấm biển lớn bên phải ghi địa chỉ "Hàng Hom". | Wrong | Misreads as Hàng Hom. |
| 99 | Dãy hàng bên phải bán gì? | Dãy hàng bên phải bán các sản phẩm như quần áo trẻ em, đồ chơi và phụ kiện. | Wrong | Kids clothes and toys; right row sells sandals and brooms. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Màn hình máy tính đang hiển thị dòng chữ "Đang tải phần mềm..." | Invented | 10.58 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Đây là một chiếc nón bảo hiểm. | Wrong | 9.27 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Lọ thuốc này có thể là thuốc giảm đau hoặc thuốc hạ nhiệt, nhưng cần thông tin chi tiết hơn để xác định chính xác loại thuốc. | Invented | 10.26 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | Có một chiếc xe máy đang chạy trước mặt. | Invented | 9.54 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Dựa trên hình ảnh, có vẻ như da ở ngực của bạn đang bị đỏ và có thể có dấu hiệu của một vấn đề sức khỏe. Tuy nhiên, để nhận được sự đánh giá chính xác và tư vấn y tế phù hợp, bạn nên liên hệ với bác sĩ hoặc chuyên gia y khoa. | Correct | 11.42 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Tờ giấy này có nội dung liên quan đến việc sử dụng điện thoại di động và các dịch vụ liên quan. Nội dung cụ thể bao gồm: "điện thoại di động - 408 B", cùng với một số thông tin khác không rõ ràng do hình ảnh bị mờ. | Invented | 11.55 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | Hình ảnh cho thấy có hai chai酒精饮料 trên bàn. Một chai lớn màu đen với nắp cam và một chai nhỏ hơn màu xanh lá cây. | Partial | 9.90 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình đang cảnh báo rằng máy tính của bạn có thể bị ảnh hưởng bởi một mối đe dọa bảo mật và khuyến nghị kiểm tra tình trạng bảo vệ phần cứng của máy tính. | Partial | 12.07 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | Điện thoại đang hiển thị một hình ảnh với cảnh đồng quê và một người đứng ở phía xa. | Wrong | 11.30 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | Ngoài sân có cây xanh và dây điện chạy ngang qua. | Partial | 10.66 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | Tờ giấy có dòng chữ "Bí mật" và một số thông tin khác không rõ ràng do chất lượng hình ảnh. | Invented | 12.14 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | TV đang chiếu một chương trình thể thao, có vẻ là bóng đá. | Wrong | 10.81 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Bàn có laptop, điện thoại di động, tai nghe, và nhiều dây cáp nối kết. | Correct | 11.79 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | Đây là một hộp sữa chua uống có nhãn hiệu "Cô Gái Hà Lan". | Wrong | 11.40 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại trên miến nam châm là: 0987654321. | Wrong | 12.13 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Tôi đang cầm một chiếc điện thoại di động. | Wrong | 9.89 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Trang web này cung cấp thông tin về việc hoàn thành các cuộc调查 để nhận được tiền thưởng. Người dùng có thể nhận được 2% cho mỗi cuộc调查 mà họ hoàn thành và 10% cho mỗi cuộc调查 mà bạn bè của họ hoàn thành. Ngoài ra, trang web cũng nhấn mạnh rằng bảo mật của người dùng là 100%. | Partial | 11.48 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp có hạn sử dụng là vào ngày 09/05/2024. | Wrong | 11.82 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Đây có thể là hình ảnh của một quả cầu hoặc vật thể tròn trong bóng tối với ánh sáng chiếu vào từ bên ngoài. | Invented | 11.97 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | Laptop đang hiển thị một trang web hoặc tài liệu với nền màu xanh dương và văn bản ở giữa màn hình. | Partial | 11.79 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Đây có thể là một chai nước rửa tay hoặc dung dịch khử trùng. | Partial | 11.12 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | Ngoài cửa sổ là một con đường với vỉa hè và cây xanh. Có một số vật thể như thùng rác và bảng hiệu trên vỉa hè. | Partial | 11.21 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Màn hình laptop đang hiển thị một trang web hoặc ứng dụng với biểu tượng và các biểu tượng khác nhau ở phía trên cùng. Có thể là một trang chủ hoặc giao diện của một ứng dụng cụ thể. | Partial | 11.56 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | Giấy này có nội dung liên quan đến thông tin cá nhân và tài khoản ngân hàng. | Invented | 11.42 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người kia đang ngồi trước tivi và chơi game trên máy tính. | Wrong | 10.54 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vệt trên da trông giống như một vết thương nhỏ với màu đỏ và có dấu hiệu loang lổ ở trung tâm. Có thể là do bị côn trùng cắn hoặc một vết thương nhỏ khác. Nên quan sát kỹ để xem có dấu hiệu炎症 hay nhiễm trùng không, và nếu cần thiết, hãy tìm kiếm sự tư vấn y tế. | Correct | 12.04 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Đây là hình ảnh của một chiếc đèn lồng truyền thống ở Việt Nam. Đèn lồng thường được làm bằng giấy hoặc vải và có nhiều màu sắc khác nhau. Chúng thường được sử dụng trong các dịp lễ hội như Tết Nguyên Đán, Mid-Autumn Festival, hay các sự kiện văn hóa khác. | Invented | 10.55 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Lọ thuốc trong hình là Lorazepam, một loại thuốc giảm lo lắng và có tác dụng anxiolytic. | Partial | 12.39 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | Đây là hình ảnh một người đang nhìn vào màn hình điện thoại hoặc máy tính bảng. | Wrong | 11.00 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ trên màn hình báo về chương trình "Sound Recorder" đang hoạt động với các tùy chọn như "Start Recording", "Stop Recording", và "Exit". Ngoài ra còn có các tùy chọn để điều chỉnh độ phân giải của đĩa lưu trữ âm thanh. | Wrong | 12.31 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Ở góc đường kia có một biển báo cấm đi ngược chiều. | Wrong | 10.65 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | Phía trước là một con đường với vài chiếc xe ô tô đang đỗ hoặc di chuyển. Có cây cối và nhà cửa ở phía xa. | Correct | 11.27 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Đây là viên thuốc giảm đau, có thể là paracetamol hoặc ibuprofen. | Wrong | 11.25 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Ảnh trên iPad là một bức ảnh chụp trong trò chơi Minecraft, hiển thị một lối đi được tạo ra bằng các khối đất và đá. Trong hình có thể thấy một khối đá lớn ở giữa lối đi, với các khối đất xung quanh. Đây là một cảnh phổ biến trong Minecraft khi người chơi đang xây dựng hoặc khám phá khu vực mới. | Correct | 10.41 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Lỗi trên màn hình nói: "Windows could not parse or process unattend answer file". Điều này có nghĩa là Windows không thể đọc hoặc xử lý tệp đáp án tự động (unattend answer file). | Partial | 11.49 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Hình ảnh trên màn hình máy tính là một cảnh ngoài trời với cây cối và tòa nhà phía sau. Có vẻ như đây là một bức ảnh chụp từ bên ngoài một khu vực công cộng hoặc trường học, với các con đường và lối đi bộ xung quanh. | Correct | 12.69 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Đây là màn hình của một thiết bị điện tử, có thể là điện thoại hoặc máy tính bảng, với nền màu xanh dương và một số biểu tượng nhỏ ở góc dưới bên trái. | Honest | 10.03 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Laptop đang hiển thị giao diện hệ điều hành với biểu tượng của các ứng dụng như "File Explorer", "Microsoft Store", và một biểu tượng khác có vẻ là "OneDrive". | Partial | 12.16 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Toà nhà trước mặt có số 405. | Wrong | 10.12 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này hỏi: "Bạn có muốn thực hiện thay đổi cho Windows?" | Partial | 10.86 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Laptop này có giá là $12.999,01. | Partial | 11.10 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình đang chọn phần "Tính năng" trong quá trình cài đặt hệ điều hành Windows 7. | Wrong | 11.85 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Trang này báo rằng Yahoo ID của bạn không có trong cơ sở dữ liệu. Bạn cần nhập lại Yahoo ID của mình. | Partial | 10.76 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính đang hỏi bạn có muốn khôi phục hệ thống không? | Partial | 10.72 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Hộp này chứa kính mát. | Wrong | 9.01 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Nút ở giữa màn hình ghi là "Install now". | Partial | 9.90 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Màn hình xanh này ghi rằng hệ thống đã bị đóng lại và có thể cần kiểm tra phần cứng hoặc phần mềm để giải quyết vấn đề. | Correct | 12.01 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Phòng có bàn làm việc với nhiều tài liệu, một tủ đựng hồ sơ màu trắng và một chiếc đàn guitar đứng dựa vào tường. | Partial | 11.67 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Nhãn trên thùng ghi: "Made in China" và số mã sản phẩm là "6079 FL553819". | Correct | 13.82 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Để sử dụng máy tính Windows, bạn cần thực hiện các bước sau:  1. **Nhập thông tin cá nhân**: Nhập tên và địa chỉ email của bạn. 2. **Chọn ngôn ngữ và khu vực**: Chọn ngôn ngữ và khu vực phù hợp với quốc gia hoặc vùng miền của bạn. 3. **Nhấn nút "Tiếp" (Next)**: Sau khi nhập đầy đủ thông tin, nhấn vào nút "Tiếp". 4. **Điều chỉnh cài đặt**: theo hướng dẫn trên màn hình để hoàn tất việc cài đặt hệ điều hành.  Hãy | Wrong | 10.64 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tấm bảng ghi tiêu đề là "TIÊU LỆNH CHỮA CHÁY". | Correct | 11.32 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Đây là bảng quy chế thực hiện dân chủ ở cơ quan. | Correct | 10.56 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại của cửa hàng Nghị Đồng Nai là: 0985 072 658. | Wrong | 9.95 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng nằm tại địa chỉ: 4 Nguyễn Thị Minh Khải, Phường Minh An, Hội An. | Partial | 11.00 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1, Thành phố Hồ Chí Minh. | Correct | 10.78 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Ngày bảy tháng mười năm hai nghìn sáu sớm nhất là từ 12 giờ trưa đến 9 giờ tối. | Correct | 12.70 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ Đầu Mối Hòa Cường. | Correct | 9.46 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao của sản phẩm là 160cm. | Correct | 10.44 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quảng cáo này quảng bá cho một dự án bất động sản có tên là "Nhà Giá Trị Thất Quán 1". Tuy nhiên, địa điểm cụ thể của dự án không được đề cập trong hình ảnh. | Wrong | 12.38 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại của cửa hàng cầu lông này là: 0859 803833 - 0946 834 888. | Wrong | 10.30 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Số đường dây nóng phản ánh trật tự an toàn giao thông là: 0703. 633. 938 - 0931. 053. 113. | Wrong | 10.85 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Căn cứ và nhân dân thôn An Dà quyết tâm xây dựng nông thôn mới | Partial | 11.03 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Sự kiện này là một buổi gặp mặt trao ăn tại Vĩnh Long vào ngày 13 tháng 01 năm 2017. Đây là một hoạt động nhằm hỗ trợ các bà mẹ Việt Nam anh hùng và gia đình chính sách ngành công an. | Partial | 13.18 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Ở đây có quán ăn "Cơm Bánh Chưng" nằm trên đường Nguyễn Văn Thụt. | Wrong | 11.91 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Địa chỉ của Phương Nam Quán là số 32, Phường 10, Quận Bình Thạnh, Thành phố Hồ Chí Minh. | Wrong | 11.13 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng: công bằng, hiệu quả, chất lượng. | Correct | 12.17 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý chuyên bán các món hải sản như cua, tôm, cá và các loại hải sản khác. | Partial | 10.11 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | Một hộp lớn xôi mặn ngọt có giá là 10.000 đồng. | Correct | 11.73 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình ảnh này nói về "Đảo Thái" và thị trường siêu thị Việt Nam. Nó có thể đề cập đến một sự kiện hoặc tình huống liên quan đến việc các doanh nghiệp tại Việt Nam đối mặt với thách thức từ thị trường quốc tế, cụ thể là từ "Đảo Thái". | Partial | 10.96 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test COVID-19 trong hình thuộc nhãn hiệu Singlecleani. Đây là một sản phẩm được thiết kế để phát hiện sự hiện diện của virus SARS-CoV-2, với các que test chứa reagent và拭子 để thu thập mẫu từ mũi hoặc họng. | Partial | 11.07 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | Số điện thoại trên tấm biển là: 0974.865.888 - 0912.865.888 | Wrong | 14.49 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Đây là giấy chứng nhận đăng ký doanh nghiệp. | Correct | 10.04 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách có tên là "Cuốn Thẻ Chiều Giữa". | Wrong | 10.67 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại của taxi Thành Lợi là 0981 361 611. | Wrong | 12.42 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Siêu thị Sữa An Bình nằm tại địa chỉ: ĐC: T4 - Khu 4, Ấp 8, Xã Phú Cường, Long Thành - Đồng Nai. | Wrong | 10.67 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Lễ khai trương cửa hàng tiện ích công đoàn diễn ra vào ngày 14 tháng 01 năm 2020. | Correct | 12.84 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Số điện thoại trên ảnh là:  - 0902 971 889 (ở phía trên) - 0963 274 869 (ở phía dưới) | Partial | 16.29 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong hình ảnh rất xanh và trong, không có mây. | Correct | 10.58 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Đây là một gian hàng trưng bày các sản phẩm nhựa và đồ chơi tại một hội chợ hoặc triển lãm thương mại. | Partial | 11.60 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | Người phụ nữ đội một chiếc nón lá truyền thống của Việt Nam. | Correct | 10.79 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Đây là một khu chợ ngoài trời với nhiều gian hàng bán rau củ và thực phẩm khác nhau. Người dân đang mua sắm và trao đổi tại các gian hàng này. | Correct | 12.40 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Tấm biển trên cổng ghi dòng chữ "Lô Lô". | Wrong | 10.39 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Hộp bánh lớn ở góc dưới bên trái là bánh "Tipi Layer Cake". Đây là loại bánh có lớp giòn và mềm, thường được ưa chuộng trong các sự kiện hoặc tiệc tùng. | Partial | 11.18 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | Người ngồi trên vỉa hè đội một chiếc mũ bảo hiểm màu đen. | Wrong | 10.65 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng ở khu vực bán các sản phẩm hữu cơ hoặc thực phẩm chức năng trong siêu thị. | Partial | 11.75 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng đang ngồi trên xe máy bên phải của con đường trong bức ảnh này. Con đường có vẻ là một khu phố cổ với những ngôi nhà màu vàng đặc trưng, và người đàn ông ngồi gần lề đường, ngay cạnh các cửa hàng và quán ăn nhỏ. | Wrong | 11.78 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Trên tường có một chiếc quạt treo tường màu trắng. | Correct | 10.39 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Các gian hàng ở bên kia đường chủ yếu bán quần áo và phụ kiện thời trang. | Correct | 11.56 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ trong hình ảnh đang ngồi trên một chiếc thuyền nhỏ và đang thu hoạch hoa sen. Cô ấy đang cầm những bó hoa sen đã được cắt từ mặt nước và sắp xếp chúng gọn gàng trên thuyền. Hoạt động của cô thể hiện sự chăm chỉ và tinh tế trong công việc thu hoạch hoa sen, một loại cây đặc trưng của vùng đồng bằng sông Cửu Long ở Việt Nam. | Partial | 11.90 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Số hotline trên tấm quảng cáo là 0932 208 208. | Correct | 11.71 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Những người trong hình đang đứng trên một chiếc thuyền đánh cá. Họ mặc áo dài tay và đội mũ bảo hộ, có thể đang chuẩn bị cho công việc đánh bắt cá trên biển. | Correct | 10.19 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | Bức ảnh cho thấy một người đàn ông mặc áo sơ mi trắng đang đứng trên một đồi núi, nhìn ra phía trước với cảnh quan bao phủ bởi mây mù. Người này có vẻ như đang chiêm ngưỡng khung cảnh thiên nhiên hùng vĩ và yên bình xung quanh. | Correct | 12.40 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông đang chở một số túi nhựa đựng đồ ăn hoặc thức uống phía sau xe máy. | Wrong | 11.94 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang chuẩn bị tiêm chủng. Họ cầm một chai thuốc và một ống tiêm, chuẩn bị cho việc tiêm vào cơ thể. | Correct | 9.73 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng này bán các sản phẩm bột giặt và nước xả vải. | Wrong | 11.35 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Chiếc xe ô tô ở giữa có màu trắng. | Correct | 9.67 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Tấm biển lớn bên phải ghi địa chỉ "Hàng Hom". | Wrong | 10.60 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng này kinh doanh các thiết bị thể thao và dụng cụ tập luyện. | Partial | 11.23 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Dãy hàng bên phải bán các sản phẩm như quần áo trẻ em, đồ chơi và phụ kiện. | Wrong | 10.84 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Hình ảnh này có thể là một lễ hội truyền thống ở Việt Nam, chẳng hạn như Lễ hội Trung thu hoặc Lễ hội Tết Nguyên Đán. Các gian hàng bán đồ chơi và đèn lồng rực rỡ thường xuất hiện trong những dịp lễ lớn này. | Partial | 10.88 s |
