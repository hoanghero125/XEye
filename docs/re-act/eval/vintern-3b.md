# Vintern-3B-beta on the Orange Pi 5

**Strong on Vietnamese scenes, weak on blind users' photos, and right at the edge of the budget.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Our conversion, rkllm-toolkit 1.3.1, w8a8 |
| License | Non-commercial |
| Size | 3B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **48.4%** |
| Correct / partial / wrong (of 91 answerable) | 30 / 28 / 33 |
| Honest / invented (of 9 unreadable) | 8 / 1 |
| Score on VizWiz / OpenViVQA | 31.7% / 62.0% |
| Flags: not Vietnamese / truncated / too long | 2 / 4 / 13 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **6.98 s** / 7.92 s |
| Questions over the 7 s budget | 49 of 100 |
| Vision encoder, median | 2.53 s |
| Prefill, median | 1.67 s |
| Decode speed, median | 8.2 tokens/s |
| Answer length, median | 26.5 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 6.0 GB |
| Highest SoC temperature | 88.6 °C |

## Findings

Score 48.4% (30 correct, 28 partial, 33 wrong): 62.0% on Vietnamese scenes but only 31.7% on the VizWiz photos. Median 7.0 s to first sound, 49 of 100 over budget.

Vintern-3B-beta is a Vietnamese fine-tune of InternViT-300M with Qwen2.5-3B, converted by us. It reads Vietnamese signs well, but on cluttered or blurred household photos it often describes the wrong thing.

Answers are long (26.5 tokens median) and 13 were flagged as too long to listen to comfortably. At 8.2 tokens per second that also leaves pauses of up to 1.5 s between sentences (p90).

It was honest on 8 of the 9 unreadable photos.

License: non-commercial only (Qwen Research License plus the terms of its handwriting training data).

## Wrong and invented answers (34)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 2 | Đây là cái gì? | Bức ảnh chụp một đôi giày màu trắng được gấp lại và đặt trên mặt bàn gỗ nâu sẫm. Giày có phần cổ cao và dây buộc ở phía trước. Không có văn bản nào xuất hiện trong bức ảnh này. | Wrong | Calls it a pair of white shoes. |
| 5 | Da ở ngực tôi trông thế nào? | Các vết sẹo trên cánh tay của bạn có thể là do các thương tích hoặc phẫu thuật trước đây. | Wrong | Talks about scars on an arm; off-topic. |
| 9 | Điện thoại đang hiện gì? | Bức ảnh là một hình minh họa đơn giản với nền trời xanh nhạt và những đám mây trắng ở phía trên. Phía dưới là một cánh đồng cỏ xanh, có một người phụ nữ mặc áo dài màu vàng đứng giữa cánh đồng. Ở góc phải của bức ảnh có một vòng tròn nhỏ chứa chữ "10" được bao quanh bởi một hình tròn màu đỏ. | Wrong | Woman in yellow dress in a field; misreads the game. |
| 10 | Ngoài sân có gì? | Có một chiếc xe máy màu xanh dương và một số dụng cụ sửa chữa nằm trên mặt đất bên cạnh cây cối. | Wrong | Claims a blue motorbike and repair tools; none present. |
| 12 | Ti vi đang chiếu chương trình gì? | Tv trong phòng khách đang phát một chương trình thể thao. | Wrong | Claims a sports programme. |
| 14 | Cái hộp bên cạnh máy tính là gì? | Cái hộp bên cạnh máy tính là một lon sữa chua của thương hiệu Lays. | Wrong | Brand Lay's right but calls it yogurt. |
| 15 | Số điện thoại trên miếng nam châm này là gì? | Số điện thoại trên miến nam châm này là 0987654321. | Wrong | Invented number 0987654321. |
| 16 | Tôi đang cầm máy gì vậy? | Tôi đang cầm một chiếc điện thoại di động trên giường. | Wrong | Calls it a mobile phone. |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp này có hạn sử dụng đến ngày 05/06/2024. | Wrong | 05/06/2024 is wrong. |
| 21 | Cái chai nhỏ trên bàn là gì? | Cái chai nhỏ trên bàn là một loại nước hoa. | Wrong | Calls it perfume; it is a Listerine mouthwash bottle. |
| 24 | Giấy này ghi chữ gì? | Câu đầu tiên nói về việc sử dụng giấy để viết và in những điều quan trọng. | Invented | Invents a first sentence's content. |
| 28 | Lọ thuốc này là thuốc gì? | Thuốc Wonder-Lorazeo | Wrong | Misreads name as 'Wonder-Lorazeo'. |
| 29 | Trước mặt tôi là gì? | Có một người đang nằm trên giường và nhìn vào máy ảnh. | Wrong | Invents a person lying on a bed looking at camera. |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ trên màn hình báo lỗi về codec âm thanh. | Wrong | Claims an audio codec error; it is Skype client message. |
| 31 | Ở góc đường kia có biển báo gì? | Ở góc đường kia có biển báo màu xanh lá cây. | Wrong | Names the green street sign, not the STOP sign. |
| 33 | Mấy viên thuốc trong túi này là gì? | Các viên thuốc trong túi này có thể là thuốc giảm đau hoặc thuốc chống viêm. | Wrong | Guesses painkiller or anti-inflammatory. |
| 38 | Laptop đang hiện gì trên màn hình? | Màn hình laptop hiển thị màu đen trống rỗng. | Wrong | Says blank black screen; desktop icons are visible. |
| 39 | Tòa nhà trước mặt là số mấy? | Số nhà trước mặt là 40. | Wrong | Says 40; it is 3. |
| 40 | Cửa sổ này hỏi gì vậy? | Cửa sổ này hỏi bạn có muốn cho phép các chương trình tải xuống và cài đặt trên máy tính của bạn hay không. | Wrong | Says download and install permission; it is change-notification settings. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình đang hiển thị giao diện của một phần mềm có tên là "Gói Tính Cho Máy tính". Phần mềm này cho phép người dùng lựa chọn các gói tính toán khác nhau, mỗi gói được đánh giá theo mức độ hiệu quả và chi phí. Ở đây, người dùng đã chọn gói "Tính toán cơ bản" với mức độ hiệu quả là 100% và chi phí là $10. | Wrong | Invents a calculation-package software with prices; nothing like the screen. |
| 45 | Trong hộp này là gì? | Bức ảnh chụp một cuốn sách được bọc trong túi nilon trong suốt. Bìa sau của cuốn sách có in hình minh họa và thông tin về tác giả, nhà xuất bản, giá bán và mã vạch.  Nội dung văn bản trên bìa sau gồm:  - Tên tác giả: "Ông Đa" - Nhà xuất bản: "NXB Trẻ" - Giá bán: "150.000 đồng" - Mã vạch: "893247600000" | Wrong | Says a book with invented author, publisher, price and barcode. |
| 46 | Nút ở giữa màn hình ghi gì? | Nút ở giữa màn hình ghi "Ready to install Windows". | Wrong | Says 'Ready to install Windows'; button reads 'Install now'. |
| 50 | Máy tính bảo tôi phải làm gì? | Có một hộp thoại trên màn hình máy tính Windows. Hộp thoại này có tiêu đề "Welcome to Windows". Bên dưới tiêu đề là logo của Microsoft và dòng chữ "Windows 10 Pro" ở bên trái, cùng với thông tin về phiên bản hệ điều hành được cài đặt (Build 9200). Dưới đó là một hộp thoại khác hiển thị nội dung: "Installing this update at your request will help ensure that you have the latest security patches and features. We recommend that you install it now." | Wrong | Invents Windows 10 Pro update dialog; screen is XP Ctrl-Alt-Delete prompt. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | Số điện thoại của cửa hàng Nghị Đồng Nai là 0983 057 206 và 0932 165 587. | Wrong | Both numbers off (…206, 0932 165 587). |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại của cửa hàng cầu lông này là 098.908 3832 - 0946.834 989. | Wrong | Both numbers misread (098.908 3832, 0946.834 989). |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng phản ánh trật tự an toàn giao thông là 0703, 839 3991 và 0353 111. | Wrong | Both numbers garbled. |
| 64 | Quán ăn nào ở đây bán cơm? | Có một quán ăn tên là "TUYÊN BÁNH" trong ảnh. | Wrong | Name misread as 'TUYÊN BÁNH'. |
| 71 | Số điện thoại trên tấm biển là gì? | ĐT: 0987.654.321 | Wrong | Placeholder-like invented number. |
| 79 | Đây là gian hàng gì? | Hình ảnh chụp một cửa hàng bán đồ chơi trẻ em với nhiều sản phẩm được trưng bày trên kệ và bàn. Các sản phẩm chủ yếu là các loại ghế nhựa màu trắng, xanh dương, hồng, vàng, đỏ, đen, cam, tím...  Có thể thấy rõ ràng các dòng chữ in trên sản phẩm như "Ghế nhựa", "Ghế chơi", "Ghế học sinh"... Ngoài ra còn có một số kệ trưng bày với nhiều loại đồ chơi khác nhau. | Wrong | Calls it a toy store with chairs; invents product text. |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Hình ảnh cho thấy một gian hàng trưng bày sản phẩm của công ty PAKONA ENGINE tại hội chợ thương mại. Gian hàng này có nhiều người đang đứng xung quanh, trong đó có hai người đàn ông mặc áo khoác màu xanh dương và đỏ đang tương tác với nhau gần khu vực trưng bày các hộp bánh. Trên kệ phía trước gian hàng là một số sản phẩm được đóng gói cẩn thận, bao gồm cả những chiếc bánh quy cao cấp như 'Layr Cake' có hình ảnh minh họa rõ ràng trên bao bì. Bên cạnh đó còn | Wrong | Rambling scene description; never answers, only mentions misspelled 'Layr Cake' as cookies. |
| 84 | Người ngồi trên vỉa hè đội gì? | Người ngồi trên vỉa hè đội một chiếc mũ màu xanh lá cây. | Wrong | Says green hat; it is a conical hat. |
| 89 | Người phụ nữ này đang làm gì? | Người phụ nữ trong ảnh đang ngồi trên một chiếc thuyền nhỏ và sử dụng dao để cắt những bông hoa cúc trắng lớn từ những bó hoa đã được thu hoạch. Cô ấy có vẻ rất tập trung vào công việc của mình, với đôi tay khéo léo cầm chặt dao và cắt từng bông hoa một cách tỉ mỉ. | Wrong | Says cutting chrysanthemums with a knife; she gathers water lily stems. |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Thật khó để xác định chính xác địa chỉ của cửa hàng THAT trên bảng hiệu vì phần còn lại bị che khuất. Tuy nhiên, có thể thấy một số thông tin như "Chủ đầu tư", "Tin cậy" và "Hàng Mã".  Có khả năng đây là một cửa hàng hoặc công ty liên quan đến kinh doanh hoặc dịch vụ tại địa chỉ này. | Wrong | Says unreadable then guesses Hàng Mã; wrong street. |
| 99 | Dãy hàng bên phải bán gì? | Dọc theo lối đi là các sạp hàng bày bán quần áo và phụ kiện trẻ em. Các sản phẩm được treo trên giá hoặc xếp chồng lên nhau. Ở phía xa, có thể thấy một số người đang mua sắm trong khu chợ này. | Wrong | Clothes and kids accessories; that is the left row. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Màn hình máy tính đang hiển thị một dòng chữ màu trắng trên nền đen. Dòng chữ này có thể là "to run" hoặc "to start". | Honest | 6.72 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Bức ảnh chụp một đôi giày màu trắng được gấp lại và đặt trên mặt bàn gỗ nâu sẫm. Giày có phần cổ cao và dây buộc ở phía trước. Không có văn bản nào xuất hiện trong bức ảnh này. | Wrong | 7.73 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Bàn tay đang cầm một chai thuốc màu đen và vàng trên mặt bàn màu xanh lam nhạt. Chai thuốc có nhãn trắng với các chi tiết về thành phần của nó. Không rõ loại thuốc cụ thể, nhưng dựa vào hình dạng và kích thước của chai, có khả năng đây là thuốc viên hoặc thuốc bột nhỏ gọn để sử dụng trong nhà bếp. | Honest | 7.47 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | Có một chiếc xe đang di chuyển và người ngồi trong xe nhìn ra ngoài cửa sổ. | Honest | 6.97 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Các vết sẹo trên cánh tay của bạn có thể là do các thương tích hoặc phẫu thuật trước đây. | Wrong | 7.77 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Tờ giấy này viết gì? | Honest | 5.27 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | Hai chai rượu vang đặt trên bàn. | Correct | 5.64 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình đang hiển thị thông báo "Your Computer is at Risk" với nội dung cảnh báo người dùng về việc máy tính của họ có thể bị tấn công và yêu cầu kiểm tra tình trạng hệ thống để đảm bảo an toàn. | Partial | 7.64 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | Bức ảnh là một hình minh họa đơn giản với nền trời xanh nhạt và những đám mây trắng ở phía trên. Phía dưới là một cánh đồng cỏ xanh, có một người phụ nữ mặc áo dài màu vàng đứng giữa cánh đồng. Ở góc phải của bức ảnh có một vòng tròn nhỏ chứa chữ "10" được bao quanh bởi một hình tròn màu đỏ. | Wrong | 7.85 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | Có một chiếc xe máy màu xanh dương và một số dụng cụ sửa chữa nằm trên mặt đất bên cạnh cây cối. | Wrong | 7.43 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | Có một tờ giấy trắng nằm trên mặt bàn gỗ màu nâu. Trên tờ giấy có chữ viết tay nhưng không rõ ràng do bị mờ và che khuất bởi phần nào đó của bức ảnh. | Honest | 6.43 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | Tv trong phòng khách đang phát một chương trình thể thao. | Wrong | 6.17 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Có một chiếc máy tính xách tay màu đen và trắng đặt trên mặt bàn gỗ. Trên bàn còn có nhiều dây cáp điện được kết nối với các thiết bị khác nhau như điện thoại di động, máy tính bảng và tai nghe. Các vật dụng này tạo thành một hỗn hợp phức tạp của thiết bị công nghệ đang sử dụng hoặc đã ngừng hoạt động. | Correct | 7.14 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | Cái hộp bên cạnh máy tính là một lon sữa chua của thương hiệu Lays. | Wrong | 6.99 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại trên miến nam châm này là 0987654321. | Wrong | 7.75 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Tôi đang cầm một chiếc điện thoại di động trên giường. | Wrong | 6.07 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Các điều khoản và điều kiện của trang web là: "Earn 30% for each survey completed", "Earn 10% for each survey completed by friends you refer", "Earn 5% for each survey completed by friends who referred you". Để bắt đầu, hãy nhấp vào nút "Get Started" trên trang này. | Partial | 6.05 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp này có hạn sử dụng đến ngày 05/06/2024. | Wrong | 7.45 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Hình ảnh có nền mờ nhạt với một vùng sáng ở góc trái và một vùng tối ở góc phải. Không có văn bản hoặc đối tượng cụ thể nào được nhìn thấy rõ ràng trong hình ảnh. | Honest | 7.73 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | Màn hình laptop hiển thị một trang web hoặc ứng dụng với màu nền xanh lam nhạt và văn bản trắng. | Partial | 7.76 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Cái chai nhỏ trên bàn là một loại nước hoa. | Wrong | 6.13 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | Bức ảnh chụp một con đường vắng vẻ với những chiếc xe đậu dọc theo lề đường. Trên bức tường bên phải của con đường là một tòa nhà cao tầng và phía xa là một cây xanh lớn. Không có văn bản nào được nhận dạng trong hình ảnh này. | Partial | 7.52 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Màn hình laptop hiển thị một số hình ảnh nhỏ và văn bản tiếng Việt ở phía dưới màn hình. | Partial | 7.42 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | Câu đầu tiên nói về việc sử dụng giấy để viết và in những điều quan trọng. | Invented | 7.09 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người đàn ông trong ảnh đang ngồi trên ghế và xem một trận bóng chày trên TV. Anh ấy có vẻ rất tập trung vào trò chơi, với đôi chân của mình được đặt thoải mái bên cạnh anh ta. | Correct | 7.27 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết trên da của bạn có màu đỏ và hơi sưng lên. Nó nằm ở phần dưới của mặt, gần mũi. Vết này có thể là dấu hiệu của một số loại bệnh hoặc tổn thương da khác nhau. | Partial | 6.85 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Hình ảnh này có vẻ như chụp một phần của một bức tường hoặc bề mặt trắng với ánh sáng chiếu vào nó. Ánh sáng tạo ra các vùng sáng và tối khác nhau trên bề mặt, nhưng không rõ ràng về chi tiết cụ thể. Bối cảnh mờ nhạt, khó xác định chính xác vị trí hoặc nội dung bên ngoài hình ảnh này. | Honest | 7.48 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Thuốc Wonder-Lorazeo | Wrong | 5.27 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | Có một người đang nằm trên giường và nhìn vào máy ảnh. | Wrong | 6.29 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ trên màn hình báo lỗi về codec âm thanh. | Wrong | 6.31 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Ở góc đường kia có biển báo màu xanh lá cây. | Wrong | 6.25 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | Có một chiếc xe màu đen đang đỗ trên đường bên cạnh bãi cỏ xanh mướt. | Correct | 7.49 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Các viên thuốc trong túi này có thể là thuốc giảm đau hoặc thuốc chống viêm. | Wrong | 6.93 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Hình ảnh chụp màn hình máy tính hiển thị một trò chơi trực tuyến với giao diện người dùng đơn giản và đồ họa pixel hóa. Góc nhìn từ phía dưới lên cao cho thấy một lối đi hẹp, tối tăm dẫn đến một điểm sáng ở giữa. Lối đi được xây dựng bằng các khối vuông màu nâu sẫm, tạo cảm giác như một con hầm hoặc đường ống. Điểm sáng nằm chính giữa và có hình dạng giống dấu cộng (+), gợi ý về một lối thoát hoặc một điểm quan trọng trong trò chơi. Bên cạnh đó là hai bức tường | Partial | 7.49 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Có một lỗi xảy ra trong quá trình cài đặt Windows. Lỗi này liên quan đến file 'autounattend.xml' và có thể do giá trị được chỉ định trong file này nằm ngoài phạm vi giá trị chấp nhận được. | Correct | 6.35 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Bức ảnh chụp một tấm bảng trắng được đặt trên nền cỏ xanh. Phía sau tấm bảng là một tòa nhà màu vàng với mái ngói đỏ và cửa sổ kính màu. Bên cạnh tòa nhà có cây xanh và đường đi lát gạch. Trên tường của tòa nhà có dòng chữ "Học viện" nhưng bị che khuất bởi tấm bảng trắng. | Partial | 6.75 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Bức ảnh là một màn hình máy tính với nền màu xanh dương nhạt chuyển dần sang xanh đậm ở phía dưới. Có hai hình chữ nhật nhỏ nằm ở góc trái của bức ảnh, nhưng không thể nhận dạng được nội dung bên trong chúng. Ở giữa màn hình có một vòng tròn sáng màu trắng bao quanh bởi các đường cong mờ nhạt, tạo hiệu ứng như ánh sáng phát ra từ nguồn sáng nào đó. | Honest | 7.78 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Màn hình laptop hiển thị màu đen trống rỗng. | Wrong | 6.32 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Số nhà trước mặt là 40. | Wrong | 5.72 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này hỏi bạn có muốn cho phép các chương trình tải xuống và cài đặt trên máy tính của bạn hay không. | Wrong | 7.84 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Laptop này có giá $12,999.01 | Partial | 6.61 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình đang hiển thị giao diện của một phần mềm có tên là "Gói Tính Cho Máy tính". Phần mềm này cho phép người dùng lựa chọn các gói tính toán khác nhau, mỗi gói được đánh giá theo mức độ hiệu quả và chi phí. Ở đây, người dùng đã chọn gói "Tính toán cơ bản" với mức độ hiệu quả là 100% và chi phí là $10. | Wrong | 7.86 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Bức ảnh chụp một phần giao diện trang web với dòng chữ "couldn't match the Yahoo! ID database." ở đầu trang và hai ô trống để nhập thông tin. Ô thứ nhất có nội dung "Yahoo! ID is:" và ô thứ hai là một ô trống để nhập mã xác thực. Dưới cùng của bức ảnh, có một phần bị che khuất nhưng chữ "WGTPV" được hiển thị rõ ràng. | Correct | 7.50 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Your computer was unable to startup Repair is checking you Do you want to restore Startup Repair can try to resto worked correctly. This repair will not change per the recent installation of a new driver. | Partial | 7.61 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Bức ảnh chụp một cuốn sách được bọc trong túi nilon trong suốt. Bìa sau của cuốn sách có in hình minh họa và thông tin về tác giả, nhà xuất bản, giá bán và mã vạch.  Nội dung văn bản trên bìa sau gồm:  - Tên tác giả: "Ông Đa" - Nhà xuất bản: "NXB Trẻ" - Giá bán: "150.000 đồng" - Mã vạch: "893247600000" | Wrong | 6.79 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Nút ở giữa màn hình ghi "Ready to install Windows". | Wrong | 6.36 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Hình ảnh hiển thị một màn hình màu xanh dương với văn bản tiếng Anh được viết bằng phông chữ trắng. Văn bản bao gồm các dòng sau: "Windows has been shut down", "seen this stop error", "green appears again, for or software is the reason.", "are or hardware is the reason.", "removes any newly installed options such as caching, disabling compression and enabling Advanced Startup option." | Correct | 7.79 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Có một chiếc ghế văn phòng màu nâu đặt ở góc trái của bức ảnh và một chiếc bàn làm việc với nhiều tài liệu được xếp chồng lên nhau bên dưới nó. Bên phải là một tủ đựng hồ sơ màu trắng, trên đó có các ngăn kéo. Ở giữa hai vật thể này là một chiếc ghế văn phòng bằng gỗ với phần lưng tựa cao hơn so với chân ghế và có bốn thanh ngang ở phía sau để cố định. | Partial | 7.47 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Nhãn trên thùng ghi "Made in China" và số "6079". | Partial | 7.21 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Có một hộp thoại trên màn hình máy tính Windows. Hộp thoại này có tiêu đề "Welcome to Windows". Bên dưới tiêu đề là logo của Microsoft và dòng chữ "Windows 10 Pro" ở bên trái, cùng với thông tin về phiên bản hệ điều hành được cài đặt (Build 9200). Dưới đó là một hộp thoại khác hiển thị nội dung: "Installing this update at your request will help ensure that you have the latest security patches and features. We recommend that you install it now." | Wrong | 6.06 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tiêu lệnh chữa cháy | Correct | 5.05 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Bảng này có tiêu đề "QUY CHẾ". | Partial | 5.94 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại của cửa hàng Nghị Đồng Nai là 0983 057 206 và 0932 165 587. | Wrong | 10.05 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng nằm tại địa chỉ 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Correct | 6.87 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1. | Correct | 5.70 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Ngày hội mua sắm giảm giá cho mẹ và bé diễn ra từ 12h đến 21h, kéo dài trong ba ngày: 7-10-2016. | Correct | 8.06 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ Đầu Mối Hòa Cường là tên của chợ này. | Correct | 6.25 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao của sản phẩm này là 160cm. | Correct | 6.47 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quận 1 | Correct | 4.79 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại của cửa hàng cầu lông này là 098.908 3832 - 0946.834 989. | Wrong | 10.19 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Đường dây nóng phản ánh trật tự an toàn giao thông là 0703, 839 3991 và 0353 111. | Wrong | 7.43 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Cán bộ và nhân dân thôn An Đa quyết tâm xây dựng nông thôn mới. | Partial | 6.90 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Một buổi gặp mặt tri ân các bà mẹ Việt Nam anh hùng gia đình chính sách ngành công an được tổ chức tại Vĩnh Long vào ngày 13 tháng 01 năm 2017. | Correct | 7.75 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Có một quán ăn tên là "TUYÊN BÁNH" trong ảnh. | Wrong | 6.93 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Phương Nam Quán nằm tại địa chỉ 492 Đường 3/2 - Phường 15 - Quận 11 - TP.HCM. | Partial | 9.30 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Bảng thông tin về Bảo hiểm Y tế Toàn dân với nội dung chính là "Góp phần tạo nguồn lực bền vững cho công tác chăm sóc sức khỏe nhân dân theo hướng công bằng, hiệu quả, chất lượng."  Bảng có hình ảnh biểu tượng của bảo hiểm xã hội và bảo hiểm y tế. | Correct | 7.92 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Bức ảnh chụp cảnh đường làng với hai biển quảng cáo lớn ở bên phải và bên trái. Biển quảng cáo bên trái có nội dung "NGỌC LY CƠM" được viết bằng chữ in hoa màu đỏ, xanh dương và trắng trên nền vàng. Bên cạnh đó còn có các biển khác như "NGỌC LY CƠM", "HẢI SẢN NGỌC LY CƠM". Biển quảng cáo bên phải có nội dung "HẢI SẢN NGỌC LY 1" được viết bằng chữ in hoa màu đỏ, xanh dương và trắng trên | Partial | 7.33 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | XỐT MẶN NGỌT HỘP LỚN GIÁ 10.000/HỘP | Correct | 7.85 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Bức ảnh là một poster quảng cáo cho siêu thị Auchin với tiêu đề "Đào Thải" gay gắt. Poster có nền màu xanh đậm và sử dụng hình ảnh minh họa của một siêu thị lớn, được đặt ở trung tâm bức ảnh. Trên cùng của poster là dòng chữ "Thị trường siêu thị Việt Nam", bên dưới là logo Auchin với dòng chữ "SUPERMARKET" phía trên. Bên cạnh đó còn có các nhãn hiệu khác như "Priceline" và "Colgate". | Partial | 7.96 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test COVID-19 này là của hãng Singleclean GT. | Partial | 6.74 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | ĐT: 0987.654.321 | Wrong | 6.52 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Bức ảnh chụp một phần giấy chứng nhận đăng ký doanh nghiệp của Công ty Cổ phần GGGO Trading Joint Stock. Giấy chứng nhận có màu vàng nhạt với các dòng chữ in đậm, được chia thành nhiều ô nhỏ. Ở góc trên bên trái là tiêu đề "Sở Kế hoạch và Đầu tư Thành phố Hồ Chí Minh", tiếp theo là "Phòng Đăng ký kinh doanh". Bên dưới là tiêu đề chính của giấy chứng nhận: "GIẤY CHỨNG NHẬN ĐĂNG KÝ DOANH NGHIỆP CÔNG TY CỔ PH | Partial | 8.09 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách có tên là "CUỐN THEO CHIỀU GIỜ". | Partial | 6.79 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại của taxi Thành Lợi là (028) 3.61.61.61. | Partial | 8.41 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Siêu thị Sữa An Bình có địa chỉ tại Tổ 14, Khu 4, Ấp 8, Xã Xuân Phước, Long Thành, Đồng Nai. | Partial | 6.57 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích công đoàn đang tổ chức lễ khai trương. | Correct | 6.44 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Hình ảnh chụp một ngôi nhà phố ba tầng với mặt tiền màu vàng nhạt. Ngôi nhà có thiết kế hiện đại với ban công và cửa sổ kính lớn. Trên tường của ngôi nhà, có các chậu cây nhỏ được trồng trên lan can ban công. Bên cạnh đó là biển số điện thoại 0902 971 889 ở phía trên cùng bên trái hình ảnh. Phía dưới cùng bên phải cũng có một biển số khác với dòng chữ 0968 274 869, cả hai đều được viết bằng màu đỏ và xanh dương. | Correct | 6.81 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong ảnh có màu xanh nhạt và sáng sủa, cho thấy thời tiết đẹp và nắng ráo. | Correct | 6.47 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Hình ảnh chụp một cửa hàng bán đồ chơi trẻ em với nhiều sản phẩm được trưng bày trên kệ và bàn. Các sản phẩm chủ yếu là các loại ghế nhựa màu trắng, xanh dương, hồng, vàng, đỏ, đen, cam, tím...  Có thể thấy rõ ràng các dòng chữ in trên sản phẩm như "Ghế nhựa", "Ghế chơi", "Ghế học sinh"... Ngoài ra còn có một số kệ trưng bày với nhiều loại đồ chơi khác nhau. | Wrong | 8.09 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | Người phụ nữ đội nón lá trên đầu. | Correct | 5.77 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Hình ảnh chụp một khu chợ ngoài trời với nhiều gian hàng bày bán các loại trái cây và rau củ quả tươi ngon. Khu chợ được bao quanh bởi những mái che bằng tôn, tạo bóng mát cho người mua sắm. Có rất đông người đang đi lại, lựa chọn sản phẩm tại các gian hàng. | Correct | 7.61 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Tấm biển trên cổng ghi "Lê Lộc". | Correct | 6.10 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Hình ảnh cho thấy một gian hàng trưng bày sản phẩm của công ty PAKONA ENGINE tại hội chợ thương mại. Gian hàng này có nhiều người đang đứng xung quanh, trong đó có hai người đàn ông mặc áo khoác màu xanh dương và đỏ đang tương tác với nhau gần khu vực trưng bày các hộp bánh. Trên kệ phía trước gian hàng là một số sản phẩm được đóng gói cẩn thận, bao gồm cả những chiếc bánh quy cao cấp như 'Layr Cake' có hình ảnh minh họa rõ ràng trên bao bì. Bên cạnh đó còn | Wrong | 8.11 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | Người ngồi trên vỉa hè đội một chiếc mũ màu xanh lá cây. | Wrong | 6.78 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng ở quầy bán sữa tươi. | Correct | 5.93 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng đang ngồi trên một chiếc xe đạp màu xanh lá cây bên phải của bức ảnh. Chiếc xe được dựng sát vào tường, gần với lối đi chính giữa con phố. Người đàn ông có vẻ như đang nghỉ ngơi hoặc chờ đợi ai đó. | Partial | 7.70 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Trên tường có treo một chiếc quạt trần. | Partial | 6.02 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Bức ảnh chụp một khu chợ đông đúc với nhiều người mua sắm và các quầy hàng bày bán quần áo. Phía trên cùng của bức ảnh là biển hiệu màu xanh dương có dòng chữ "SHOPPING CENTER" được viết bằng tiếng Anh, bên dưới là một tấm bạt che nắng màu trắng kẻ sọc xanh. Bên trái bức ảnh là một dãy gian hàng với nhiều người đang mua sắm và đi lại. Phía trước các quầy hàng là những chiếc xe máy đang di chuyển. | Partial | 8.02 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ trong ảnh đang ngồi trên một chiếc thuyền nhỏ và sử dụng dao để cắt những bông hoa cúc trắng lớn từ những bó hoa đã được thu hoạch. Cô ấy có vẻ rất tập trung vào công việc của mình, với đôi tay khéo léo cầm chặt dao và cắt từng bông hoa một cách tỉ mỉ. | Wrong | 7.52 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Số điện thoại của showroom Mitsubishi Tây Ninh được hiển thị rõ ràng ở góc trên bên phải của hình ảnh là 0932 208 208. Đây có thể là số liên hệ để khách hàng muốn biết thêm thông tin về sự kiện ra mắt xe Triton Athlete hoặc các dịch vụ khác mà showroom cung cấp. | Correct | 7.58 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Họ đang đứng trên một chiếc thuyền đánh cá. | Correct | 5.88 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | Bạn nam đang đứng trên đỉnh núi cao, nhìn ra khung cảnh thiên nhiên hùng vĩ phía trước. | Correct | 7.76 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông này chở một đống đồ vật phía sau xe. | Partial | 6.57 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người phụ nữ trong ảnh đang tiêm thuốc cho một người khác. | Partial | 6.35 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng trong ảnh có vẻ như là một cửa hàng chuyên về sơn và vật liệu xây dựng. Điều này được suy luận từ các sản phẩm được trưng bày trên kệ, bao gồm nhiều loại hộp sơn với nhãn hiệu khác nhau, cùng với các thùng carton chứa nguyên vật liệu hoặc phụ kiện liên quan đến việc thi công sơn. | Correct | 7.46 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Chiếc xe ô tô ở giữa có màu trắng. | Correct | 5.82 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Thật khó để xác định chính xác địa chỉ của cửa hàng THAT trên bảng hiệu vì phần còn lại bị che khuất. Tuy nhiên, có thể thấy một số thông tin như "Chủ đầu tư", "Tin cậy" và "Hàng Mã".  Có khả năng đây là một cửa hàng hoặc công ty liên quan đến kinh doanh hoặc dịch vụ tại địa chỉ này. | Wrong | 7.48 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng này kinh doanh các loại máy tập thể dục và ghế massage. | Correct | 6.87 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Dọc theo lối đi là các sạp hàng bày bán quần áo và phụ kiện trẻ em. Các sản phẩm được treo trên giá hoặc xếp chồng lên nhau. Ở phía xa, có thể thấy một số người đang mua sắm trong khu chợ này. | Wrong | 7.35 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Họ đang tham gia một lễ hội truyền thống. | Partial | 5.98 s |
