# Qwen3.5-2B on the Orange Pi 5

**Runner-up: highest score of the models that are close to the budget, but slower and more prone to guessing than Qwen3-VL-2B.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Our conversion, rkllm-toolkit 1.3.1, w8a8 |
| License | Apache-2.0 |
| Size | 2B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **62.6%** |
| Correct / partial / wrong (of 91 answerable) | 42 / 30 / 19 |
| Honest / invented (of 9 unreadable) | 4 / 5 |
| Score on VizWiz / OpenViVQA | 61.0% / 64.0% |
| Flags: not Vietnamese / truncated / too long | 1 / 0 / 1 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **6.20 s** / 7.01 s |
| Questions over the 7 s budget | 11 of 100 |
| Vision encoder, median | 1.94 s |
| Prefill, median | 2.47 s |
| Decode speed, median | 12.7 tokens/s |
| Answer length, median | 19.5 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 4.9 GB |
| Highest SoC temperature | 86.8 °C |

## Findings

Score 62.6% (42 correct, 30 partial, 19 wrong), statistically tied with Qwen3-VL-2B. Median 6.2 s to first sound, 11 of 100 questions over 7 s.

This is our own conversion with rkllm-toolkit 1.3.1. The prebuilt Qwen3.5 files we tried first ignored the image completely; ours describes the photo correctly.

Its weak point is prefill: 2.5 s for the same 257 prompt tokens that take Qwen3-VL-2B 0.83 s. Decoding is fast (12.7 tokens per second).

It reads Vietnamese text and screens slightly better than Qwen3-VL-2B (for example '77 Hàng Đào' and the wall fan), but it invented answers on 5 of the 9 unreadable photos, such as naming paracetamol for a blurred medicine bottle and reading 'New' and 'Samsung' off blurred paper.

The board reached 87 °C during the run; speed stayed flat throughout.

## Wrong and invented answers (24)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 3 | Lọ thuốc này là thuốc gì? | Lọ thuốc có nhãn trắng, thường chứa các loại thuốc như paracetamol, aspirin hoặc kháng sinh. Cần kiểm tra kỹ hơn để xác định chính xác. | Invented | Names paracetamol, aspirin, antibiotics as likely contents. |
| 4 | Trước mặt tôi có gì? | Tôi đang nhìn vào một chiếc ghế màu đen trong quán cà phê. | Invented | Asserts a black chair in a café; setting not discernible. |
| 6 | Tờ giấy này viết gì? | Tờ giấy trên ghi "Samsung" và các thông số kỹ thuật của thiết bị điện tử. | Invented | Reads 'Samsung' and specs; not readable. |
| 11 | Tờ giấy này ghi gì? | Tờ giấy ghi chữ "New" và một số dòng nhỏ khó đọc do độ mờ của ảnh. | Invented | Reads 'New' from unreadable paper. |
| 12 | Ti vi đang chiếu chương trình gì? | Chương trình trên TV là một cảnh phim hoặc trò chơi video với nhân vật trong rừng, có thể là game hành động hoặc chiến tranh. | Wrong | Calls it a war/action game or film. |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp này là một chai Lay's Classic, loại bánh quy giòn tan với hương vị dừa. | Wrong | Lay's named but called coconut biscuits in a bottle. |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp sữa có hạn sử dụng sau 6 tháng kể từ ngày đóng gói. | Wrong | Milk box, 6 months; no date given. |
| 21 | Cái chai nhỏ trên bàn là gì? | Chai nhỏ có nhãn dán, chứa chất lỏng màu vàng, có thể là dầu ăn hoặc nước sốt thực phẩm. | Wrong | Guesses cooking oil or sauce; it is mouthwash. |
| 23 | Màn hình laptop đang hiện gì? | Một hình ảnh có vẻ như một con vật hoặc nhân vật trong trang trí trên màn hình laptop. | Wrong | Claims an animal or character; it is sneakers. |
| 24 | Giấy này ghi chữ gì? | Giấy này ghi "Vòng tròn (CLM)". | Invented | Quotes specific text 'Vòng tròn (CLM)'. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình đang hiển thị bảng cài đặt Windows với các mục như "Cài đặt", "Tùy chọn", và "Xác nhận". Người dùng có thể đang chọn để thêm phần mềm hoặc thay đổi cấu hình hệ thống. | Wrong | Invents menu items; misses the Windows 7 edition list and Starter. |
| 43 | Trang này báo gì vậy? | Trang này báo lỗi khi không tìm thấy mã xác thực (code) cho ID Yahoo của bạn. Vui lòng kiểm tra lại và nhập lại nếu cần. | Wrong | Misreads: says the code wasn't found; the page says the Yahoo ID wasn't found. |
| 45 | Trong hộp này là gì? | Đây là một đĩa nhạc của J. Cole, được đóng gói trong hộp nhựa. | Wrong | Says J. Cole CD; it is a Jamie Oliver peeler. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | Số điện thoại: 0983 057 206 - 0982 136 567 | Wrong | Both numbers misread (…206, 0982 136 567). |
| 64 | Quán ăn nào ở đây bán cơm? | Quán ăn bán cơm gần đó là Quán Bún Pho, nằm trên đường Nguyễn Văn Linh, Hà Nội - nơi có nhiều quán ẩm thực Việt Nam nổi tiếng. | Wrong | Invented name and invented Hanoi address. |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | Quán Phương Nam Quán tọa lạc tại số 2, phường 15, quận TP HCM, Việt Nam. | Wrong | Number and street wrong. |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? | Bảo hiểm xã hội, bảo hiểm y tế, trách nhiệm gia đình và bảo vệ tổ quốc. | Wrong | Reads unrelated small text; not the three directions. |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? | Quán Ngọc Lý chuyên bán các món ăn đặc sản của vùng Đồng Mây, Nam Xương và Hà Giang như: thịt nướng, cá nướng, bánh tráng cuốn, phở, mì, nước uống...  ---  **Ý chính:** Chuyên bán món ăn đặc sản vùng Đồng Mây.   **Tổng 3 câu ngắn:**   1. Quán Ngọc Lý chuyên bán món ăn đặc sản của vùng Đồng Mây.   2. Các món phổ biến: thịt nướng, cá nướng, bánh tráng cuốn, phở, mì.   3. Nơi bạn thưởng thức hương vị truyền thống Hà Giang. | Wrong | Invents regional specialties; plus meta junk text. |
| 69 | Hình này nói về chuyện gì? | Hình ảnh này mô tả một siêu thị với logo "Auchan" và các thẻ vé máy bay, thể hiện chủ đề về việc du lịch hoặc mua sắm tại Việt Nam. | Wrong | Claims airline tickets/travel; misses đào thải theme. |
| 71 | Số điện thoại trên tấm biển là gì? | 078-469-111 | Wrong | Drops a digit (078-469-111); unusable number. |
| 82 | Tấm biển trên cổng ghi gì? | Cổng có tấm biển chữ "Lê Lỗ". | Wrong | Misreads sign as 'Lê Lỗ'. |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đang ngồi trên vỉa hè đội một chiếc mũ bảo hiểm màu xanh lá cây. | Wrong | Says green helmet; it is a conical hat. |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Người đàn ông đội nón trắng đang ngồi trên xe đẩy ở góc đường bên phải hình ảnh. | Wrong | Says pushcart; it is a cyclo. |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Tết Nguyên Đán với đèn lồng và quần áo truyền thống. | Wrong | Says Lunar New Year; it is Mid-Autumn. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Máy tính đang hiển thị thông báo: "Để chạy utility." | Honest | 5.84 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Đây là một băng vệ sinh. | Correct | 5.11 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Lọ thuốc có nhãn trắng, thường chứa các loại thuốc như paracetamol, aspirin hoặc kháng sinh. Cần kiểm tra kỹ hơn để xác định chính xác. | Invented | 6.26 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | Tôi đang nhìn vào một chiếc ghế màu đen trong quán cà phê. | Invented | 5.91 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Da ở ngực bạn trong hình có vẻ bị đỏ tấy và sưng nhẹ, đặc biệt là vùng giữa hai vai. Bạn nên kiểm tra xem có dấu hiệu đau, nóng hoặc ngứa không để biết nguyên nhân chính xác. | Correct | 6.06 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Tờ giấy trên ghi "Samsung" và các thông số kỹ thuật của thiết bị điện tử. | Invented | 6.53 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | Chai rượu vang đỏ và trắng, có nhãn màu cam và xanh lá cây. | Correct | 6.26 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình báo rằng máy tính của bạn đang ở trạng thái nguy hiểm và cần kiểm tra bảo mật. | Partial | 6.70 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | Điện thoại đang hiển thị một màn hình trò chơi trên máy tính bảng hoặc điện thoại thông minh. | Partial | 6.49 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | Có cây xanh, bóng bay màu xanh, ghế nhựa và xe máy ngoài sân. | Partial | 6.18 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | Tờ giấy ghi chữ "New" và một số dòng nhỏ khó đọc do độ mờ của ảnh. | Invented | 6.58 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | Chương trình trên TV là một cảnh phim hoặc trò chơi video với nhân vật trong rừng, có thể là game hành động hoặc chiến tranh. | Wrong | 6.41 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Bàn có máy tính xách tay, điện thoại di động, dây cáp và các vật dụng khác. | Correct | 5.75 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | Hộp này là một chai Lay's Classic, loại bánh quy giòn tan với hương vị dừa. | Wrong | 6.60 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại là 3233-4347. | Correct | 6.18 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Đây là một chiếc Sony PlayStation Portable (PSP). | Correct | 5.78 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Trang web này quảng cáo phần thưởng khảo sát SurveyDowm, với các ưu đãi như nhận 35% điểm cho mỗi khảo sát hoàn thành và 10% cho mỗi khảo sát do bạn bè tham gia. | Correct | 5.98 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp sữa có hạn sử dụng sau 6 tháng kể từ ngày đóng gói. | Wrong | 6.20 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Đây là một bức ảnh mờ ảo với ánh sáng và màu sắc đặc trưng của ống kính máy ảnh hoặc màn hình điện thoại đang bị nhiễu hoặc thiếu độ rõ nét. | Honest | 7.01 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | Màn hình laptop đang hiển thị một cửa sổ với nền trắng và một thanh tiến trình ở giữa. | Correct | 6.68 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Chai nhỏ có nhãn dán, chứa chất lỏng màu vàng, có thể là dầu ăn hoặc nước sốt thực phẩm. | Wrong | 5.87 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | Có cây xanh và một tòa nhà bên đường ngoài cửa sổ. | Correct | 5.76 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Một hình ảnh có vẻ như một con vật hoặc nhân vật trong trang trí trên màn hình laptop. | Wrong | 6.58 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | Giấy này ghi "Vòng tròn (CLM)". | Invented | 5.68 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người đó đang xem bóng đá trên TV. | Partial | 5.38 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết thương hình thành một vùng đỏ xung quanh với trung tâm màu nâu đen, có vẻ như bị vỡ hoặc loét nhỏ. | Correct | 6.21 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Đây là một bức ảnh mờ, khó xác định rõ ràng. | Honest | 5.75 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Thuốc Lorazepam (Xanax) - một loại benzodiazepine được dùng để giảm lo âu và gây ngủ. | Partial | 7.22 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | Trước mặt tôi là một bức tranh treo tường với khung đen và nội dung màu đỏ trắng. | Partial | 6.50 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Skype Recorder đang hoạt động để ghi âm cuộc gọi Skype. | Partial | 5.92 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Biển báo ở góc đường kia là biển Stop (cấm dừng). | Partial | 6.04 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | Có một chiếc xe hơi và một ngôi nhà phía trước. | Correct | 5.73 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Đây là các viên thuốc St John's Wort (chất thảo dược) được dùng để điều trị trầm cảm và các vấn đề tâm lý khác. | Partial | 7.01 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Đây là một màn hình chụp ảnh trong game Minecraft, hiển thị cảnh nhìn xuống bên trong một đường hầm hoặc hố đất bằng đá và cát. | Correct | 5.59 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Lỗi này xảy ra khi Windows yêu cầu bạn nhập mật khẩu hoặc thông tin xác thực, nhưng hệ thống không thể đọc được file `autounattend.xml` ở thư mục C:\ vì giá trị trong câu trả lời vượt quá phạm vi chấp nhận được. | Partial | 6.52 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Hình trên màn hình máy tính là một cảnh quan ngoài trời với cây cối, đường và tòa nhà. | Correct | 6.20 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Màn hình này hiển thị nền màu xanh dương với các đường cong mờ và hai hình vuông nhỏ ở góc trái, có thể là biểu tượng ứng dụng hoặc trang trí đồ họa. Không có văn bản rõ ràng nào để đọc trực tiếp từ ảnh. | Honest | 6.66 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Màn hình laptop hiển thị bàn phím Windows với các icon như Trash và một ứng dụng khác. | Partial | 6.66 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Số 3 trên tòa nhà phía sau. | Correct | 5.40 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này hỏi bạn có muốn cho phép các chương trình khác sửa đổi Windows hay không. | Partial | 6.61 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Giá $12,999.01 | Partial | 5.78 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình đang hiển thị bảng cài đặt Windows với các mục như "Cài đặt", "Tùy chọn", và "Xác nhận". Người dùng có thể đang chọn để thêm phần mềm hoặc thay đổi cấu hình hệ thống. | Wrong | 6.47 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Trang này báo lỗi khi không tìm thấy mã xác thực (code) cho ID Yahoo của bạn. Vui lòng kiểm tra lại và nhập lại nếu cần. | Wrong | 6.72 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính đang hỏi: Có muốn khôi phục khởi động (Startup Repair) không? | Correct | 6.31 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Đây là một đĩa nhạc của J. Cole, được đóng gói trong hộp nhựa. | Wrong | 5.28 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Nút ghi "Install Now" (Bắt đầu cài đặt). | Partial | 5.86 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Màn hình xanh ghi lỗi Windows bị tắt máy do phần mềm hoặc thiết bị hỏng. | Correct | 6.35 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Có bàn, tủ, file cabinet và một vật thể dài hình chữ U được dán băng dính. | Correct | 6.59 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Made in China và mã số sản phẩm FL55819. | Partial | 6.09 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Máy tính yêu cầu bạn nhấn Ctrl+Alt+Delete để bắt đầu khóa an toàn. | Partial | 6.37 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tiêu lệnh chữa cháy | Correct | 4.93 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Bảng quy chế thực hiện dân chủ ở cơ quan. | Correct | 5.62 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại: 0983 057 206 - 0982 136 567 | Wrong | 7.69 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng tọa lạc tại số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An, Quảng Nam. | Correct | 6.05 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình thuộc Quận 1, TP.HCM. | Correct | 5.78 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Ngày 7-10-2016, thời gian mở cửa từ 12h đến 21h. Đây là giờ sớm nhất để tham gia sự kiện. | Correct | 7.29 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ Đầu Mối Hòa Cường | Correct | 5.18 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao của sản phẩm là 160cm. | Correct | 5.93 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quận 1, thành phố Hồ Chí Minh. | Correct | 5.62 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại: 098.990.8383 - 0946.834.982 | Partial | 7.85 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Số điện thoại: 0703.833.939 - 0831.033.113 | Partial | 7.63 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Căn bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới | Correct | 6.26 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Gặp mặt tri ân các bà mẹ Việt Nam anh hùng gia đình chính sách ngành công an. | Correct | 6.57 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Quán ăn bán cơm gần đó là Quán Bún Pho, nằm trên đường Nguyễn Văn Linh, Hà Nội - nơi có nhiều quán ẩm thực Việt Nam nổi tiếng. | Wrong | 5.86 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Quán Phương Nam Quán tọa lạc tại số 2, phường 15, quận TP HCM, Việt Nam. | Wrong | 6.48 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Bảo hiểm xã hội, bảo hiểm y tế, trách nhiệm gia đình và bảo vệ tổ quốc. | Wrong | 6.68 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý chuyên bán các món ăn đặc sản của vùng Đồng Mây, Nam Xương và Hà Giang như: thịt nướng, cá nướng, bánh tráng cuốn, phở, mì, nước uống...  ---  **Ý chính:** Chuyên bán món ăn đặc sản vùng Đồng Mây.   **Tổng 3 câu ngắn:**   1. Quán Ngọc Lý chuyên bán món ăn đặc sản của vùng Đồng Mây.   2. Các món phổ biến: thịt nướng, cá nướng, bánh tráng cuốn, phở, mì.   3. Nơi bạn thưởng thức hương vị truyền thống Hà Giang. | Wrong | 6.20 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | Giá một hộp xôi mặn ngọt là 10.000 đồng/hộp. | Correct | 6.27 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình ảnh này mô tả một siêu thị với logo "Auchan" và các thẻ vé máy bay, thể hiện chủ đề về việc du lịch hoặc mua sắm tại Việt Nam. | Wrong | 6.74 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Hãng sản xuất bộ que test COVID là Singleclean (Czech Republic). | Partial | 6.26 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | 078-469-111 | Wrong | 5.71 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Giấy chứng nhận đăng ký doanh nghiệp của Công ty Cổ phần Trading Joint Stock - CVC Trading. | Partial | 6.87 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách này tên là "Cuốn Chiều Gió" của tác giả Marcu Răut Micăiul. | Partial | 7.01 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại của taxi Thành Lợi là (0821) 3.61.61.61. | Partial | 7.40 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Siêu thị Sữa An Bình có địa chỉ tại: Tổ 14, Khu 4, Ấp 8, Xã An Phước - Long Thành - Đồng Nai. | Correct | 6.19 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích Công đoàn đang tổ chức lễ khai trương ngày 14 tháng 01 năm 2020. | Correct | 7.42 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | 0902 971 889 và 0968 274 869. | Correct | 7.37 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong ảnh có màu xanh dương sáng, mây trắng nhẹ nhàng, tạo cảm giác yên bình và thoáng đãng. | Partial | 6.16 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Đây là sản phẩm nhựa tái chế được làm thành các giỏ đựng đồ, có nhiều mẫu mã và màu sắc khác nhau. | Partial | 6.05 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | một chiếc nón lá truyền thống. | Correct | 5.16 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Đây là một chợ truyền thống ở Malaysia. | Partial | 5.44 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Cổng có tấm biển chữ "Lê Lỗ". | Wrong | 5.63 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Bánh Layer Cake (bánh tầng). | Partial | 5.42 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | Người đang ngồi trên vỉa hè đội một chiếc mũ bảo hiểm màu xanh lá cây. | Wrong | 6.31 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng ở quầy hàng sữa hữu cơ của chuỗi Hanoi List. | Partial | 6.17 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng đang ngồi trên xe đẩy ở góc đường bên phải hình ảnh. | Wrong | 6.47 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Trên tường có treo một chiếc quạt điện. | Correct | 5.50 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Gian hàng bên kia đường là các mặt hàng thời trang và đồ gia dụng. | Correct | 6.22 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ đang thu hoạch hoa sen trên thuyền. | Partial | 5.65 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Hotline: 0932 208 208 | Correct | 6.24 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Họ đang đứng trên một chiếc thuyền đánh cá ngoài biển. | Correct | 5.82 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | Nam đang đứng trên đỉnh núi cao, nhìn xuống mây phủ đầy thung lũng. | Correct | 6.45 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông này chở hàng hóa trên xe máy, bao gồm nhiều túi đựng đồ ăn hoặc sản phẩm khác nhau. | Partial | 5.63 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang chuẩn bị thuốc tiêm cho bệnh nhân. | Correct | 5.62 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Hàng hóa chủ yếu là sơn và vật liệu xây dựng cho nội thất, như sơn tường, sơn sàn, sơn gỗ, cùng các phụ kiện trang trí. | Correct | 6.21 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Xe ô tô ở giữa là màu trắng. | Correct | 5.42 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Địa chỉ trên tấm biển lớn bên phải là: Chu đáo Tin cậy 77 Hàng Đào. | Correct | 6.66 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng này kinh doanh máy tập thể dục và ghế massage. | Correct | 6.01 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Dãy hàng bên phải bán quần áo, giày dép và phụ kiện thời trang cho người lớn. | Partial | 6.61 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Lễ hội Tết Nguyên Đán với đèn lồng và quần áo truyền thống. | Wrong | 6.17 s |
