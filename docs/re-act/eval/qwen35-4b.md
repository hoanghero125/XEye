# Qwen3.5-4B on the Orange Pi 5

**The highest score of all seven, but 13 s to first sound: every question is over budget.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Our conversion, rkllm-toolkit 1.3.1, w8a8 |
| License | Apache-2.0 |
| Size | 4B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **65.9%** |
| Correct / partial / wrong (of 91 answerable) | 42 / 36 / 13 |
| Honest / invented (of 9 unreadable) | 8 / 1 |
| Score on VizWiz / OpenViVQA | 65.9% / 66.0% |
| Flags: not Vietnamese / truncated / too long | 0 / 0 / 0 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **13.14 s** / 14.80 s |
| Questions over the 7 s budget | 100 of 100 |
| Vision encoder, median | 1.99 s |
| Prefill, median | 8.40 s |
| Decode speed, median | 5.2 tokens/s |
| Answer length, median | 34.0 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 7.5 GB |
| Highest SoC temperature | 89.4 °C |

## Findings

Score 65.9% (42 correct, 36 partial, 13 wrong), the fewest wrong answers. Median 13.1 s to first sound, p90 14.8 s.

Our own conversion; the prebuilt 4B failed on the NPU. Prefill is the problem: 8.4 s median for 257 tokens.

Prefill grew during the run, from 6.4 s on the first ten questions to 8.7 s on the last ten, as the chip went from 72 to 89 °C with 7.5 GB of 8 GB in use. No other model slowed down this way. The cause (heat, memory pressure or both) is not isolated; the NPU clock still read 1 GHz.

An earlier run of this model was cancelled because a file copy was running at the same time. That copy slowed Piper, but the prefill slowdown seen then turned out to be this same drift, not the copy.

It was honest on 8 of the 9 unreadable photos. It is the quality ceiling of this test, useful as a reference or as a teacher for distillation, not for the device.

## Wrong and invented answers (14)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình hiển thị dòng chữ "Press any key to run setup utility". Đây là thông báo yêu cầu người dùng nhấn phím để chạy công cụ cài đặt. | Invented | Invents full message 'Press any key to run setup utility'. |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp này không có ngày hết hạn rõ ràng trên bề mặt. Bạn cần kiểm tra kỹ phần ghi chú hoặc hỏi người bán hàng để biết chính xác. | Wrong | Says no clear date; 'MAY 12 13' is printed. |
| 39 | Tòa nhà trước mặt là số mấy? | Toà nhà có số 5 trên tường. Số này nằm ở góc phải của công trình. | Wrong | Says number 5; it is 3. |
| 41 | Cái laptop này giá bao nhiêu? | Giá laptop là 12.999,01 đồng. Đây là dòng Lenovo Yoga Hybrid Core i3. Sản phẩm đang được bán tại siêu thị trong nước. | Wrong | States price in Vietnamese đồng, badly misleading; omits card price; store isn't domestic. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình đang chọn phần mềm Android Game. Đây là ứng dụng di động được tải xuống cho máy tính. Người dùng có thể cài đặt để chơi game trên PC. | Wrong | Claims an Android game; screen is Windows 7 edition selection. |
| 45 | Trong hộp này là gì? | Đây là album nhạc của ca sĩ James Blunt. Album được đóng gói trong bao bì nhựa mới. Bìa có hình ảnh nghệ sĩ và tên bài hát "You're Beautiful". | Wrong | Says James Blunt album; it is a Jamie Oliver 3-in-1 peeler. |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? | Số điện thoại của cửa hàng là 0983.657.265 và 0982.136.587. | Wrong | Both numbers misread (0983.657.265, 0982.136.587). |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? | Sớm nhất là 21h ngày bảy tháng mười năm hai nghìn sáu. | Wrong | Says 21h, which is the closing time; earliest is 12h. |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Cửa hàng có số điện thoại 0984.634.982 và 198.990.8383. | Wrong | Both numbers misread (0984.634.982, 198.990.8383). |
| 64 | Quán ăn nào ở đây bán cơm? | Cơm Rùa Pho là quán bán cơm trong ảnh. | Wrong | Invented name 'Cơm Rùa Pho'. |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại trên biển là 096.865.7111. Đây là liên hệ của quán bánh ngọt và chuẩn vị tự nhiên ở Tây Ninh. Bạn có thể gọi để đặt hàng hoặc hỏi thêm về món ăn. | Wrong | Number wrong (096.865.7111); invents details. |
| 73 | Cuốn sách này tên là gì? | Cuốn sách này tên là "Chiều Gió". Tác giả là Marguerite Duras. Đây là một tác phẩm nổi tiếng của nhà văn người Pháp. | Wrong | Wrong title and wrong author (Duras). |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển trên cổng ghi "Lê Léo". Đây là tên của một địa điểm hoặc khu vực cụ thể. | Wrong | Misreads sign as 'Lê Léo'. |
| 84 | Người ngồi trên vỉa hè đội gì? | Người ngồi trên vỉa hè đội mũ bảo hiểm. | Wrong | Says helmet; it is a conical hat. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Màn hình hiển thị dòng chữ "Press any key to run setup utility". Đây là thông báo yêu cầu người dùng nhấn phím để chạy công cụ cài đặt. | Invented | 11.71 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Đây là một miếng băng vệ sinh. Nó được đặt trên mặt bàn gỗ. | Correct | 9.88 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Không thể xác định được loại thuốc từ hình ảnh này. Nhãn dán bị mờ và không rõ chi tiết sản phẩm. Cần xem xét thêm thông tin hoặc chụp cận cảnh để nhận diện chính xác. | Honest | 10.77 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | Trước mắt bạn là một chiếc ghế trong xe hơi đang chuyển động nhanh. Hình ảnh bị mờ do tốc độ di chuyển hoặc camera rung lắc mạnh. Không thể xác định rõ chi tiết bên ngoài cửa sổ. | Honest | 11.56 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Da của bạn có vẻ đỏ và hơi sưng nhẹ. Có thể do kích ứng hoặc mẩn ngứa. Nên nghỉ ngơi và tránh tiếp xúc với chất gây dị ứng để giảm triệu chứng. | Correct | 10.90 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Không thể đọc được nội dung trên tờ giấy do ảnh bị mờ và góc chụp hạn chế. Giấy có vẻ là một phần của thiết bị điện tử hoặc máy in. Không đủ thông tin để xác định chi tiết. | Honest | 12.32 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | Hai chai rượu vang đang đứng trên bàn. Chai bên trái màu xanh, chai bên phải có nhãn hình sóng biển. Chúng được đặt cạnh một chiếc cốc và hộp giấy. | Correct | 10.25 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình cảnh báo máy tính có nguy cơ bị tấn công. Người dùng cần kiểm tra trạng thái để bảo vệ hệ thống. | Partial | 11.22 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | Điện thoại đang hiển thị một trò chơi điện tử trên màn hình. Hình ảnh trong game có nhân vật và cảnh quan màu xanh. Đây là một ứng dụng giải trí được tải lên thiết bị di động. | Partial | 11.17 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | Có cây xanh, hàng rào và một vài đồ chơi trẻ em. Một người đang đứng bên ngoài gần khu vực đó. | Correct | 11.15 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | Tờ giấy ghi chữ viết tay khó đọc. Nội dung cụ thể không rõ ràng do hình ảnh mờ. Có thể là danh sách hoặc ghi chú cá nhân. | Honest | 10.41 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | TV đang chiếu phim hành động ngoài trời. Màn hình hiển thị cảnh người đàn ông trong rừng với ánh sáng mạnh. Không có thông tin chi tiết về tên phim hay kênh phát sóng. | Partial | 10.24 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Trên bàn có laptop và nhiều dây điện rối rắm. Các thiết bị công nghệ được xếp chồng lên nhau. Không gian làm việc trông khá hỗn loạn với nhiều cáp kết nối. | Correct | 10.98 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | Cái hộp đó là khoai tây chiên Lay's. Nó được đặt cạnh laptop trên bàn làm việc. | Correct | 10.60 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại trên miếng nam châm là 3233-4347. | Correct | 12.42 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Đó là một chiếc PlayStation Portable (PSP). Nó là một máy chơi game cầm tay của Sony. | Correct | 10.89 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Trang web này mời bạn làm khảo sát để kiếm tiền. Bạn có thể nhận thưởng khi hoàn thành khảo sát hoặc giới thiệu bạn bè tham gia. | Partial | 11.08 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp này không có ngày hết hạn rõ ràng trên bề mặt. Bạn cần kiểm tra kỹ phần ghi chú hoặc hỏi người bán hàng để biết chính xác. | Wrong | 11.45 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Đây là một bức ảnh mờ với ánh sáng và màu sắc không rõ ràng. Không thể xác định chính xác đối tượng trong hình do chất lượng thấp. | Honest | 11.92 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | Laptop hiển thị một cửa sổ trắng với nền xanh dương. Màn hình có vẻ đang chạy phần mềm hoặc trình duyệt web. Hình ảnh bị mờ và ánh sáng phản chiếu làm khó quan sát chi tiết nội dung cụ thể. | Correct | 11.51 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Cái chai nhỏ có thể là lọ thuốc hoặc dung dịch y tế. Nó được đặt cạnh máy tính và bàn phím. Không rõ chính xác loại chất bên trong nhưng thường thấy ở văn phòng. | Partial | 11.97 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | Ngoài cửa sổ là một con đường và tòa nhà. Có cây xanh và cột đèn trên đường phố. | Correct | 11.39 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Màn hình laptop hiển thị một số biểu tượng trên nền trắng sáng. Có thể đây là giao diện máy tính hoặc trình duyệt web. Hình ảnh khá mờ và khó phân tích chi tiết. | Partial | 12.30 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | Giấy này có dòng chữ mờ và khó đọc rõ ràng. Không thể xác định nội dung chính xác do chất lượng ảnh kém. | Honest | 11.83 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người kia đang ngồi xem bóng chày trên TV. Anh ấy có vẻ tập trung vào màn hình. Không rõ anh ấy có chơi game hay chỉ quan sát không. | Correct | 11.47 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết thương có dấu hiệu nhiễm trùng với vùng đỏ sưng quanh đó. Bạn cần chăm sóc cẩn thận và đi khám bác sĩ ngay để tránh biến chứng nguy hiểm. | Partial | 12.47 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Đây là một bức ảnh bị mờ và không thể xác định được địa điểm cụ thể. Hình ảnh chỉ cho thấy các vùng sáng tối mà không có chi tiết rõ ràng để nhận diện. Do đó, không thể trả lời chính xác đây là đâu. | Honest | 13.02 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Đây là Lorazepam (Ativan), một loại thuốc an thần. Nó được dùng để giảm lo âu và gây mê trong phẫu thuật. Cần lưu ý sử dụng theo chỉ định của bác sĩ. | Partial | 12.54 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | Trước mắt bạn là một bức ảnh chụp mờ và gần gũi với người khác. Hình ảnh này có thể là do camera bị che hoặc chuyển động nhanh gây ra. Bạn nên cố gắng ổn định tay để lấy lại hình ảnh rõ ràng hơn. | Partial | 13.32 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ là Skype Recorder MP3 để ghi âm thoại. Người dùng đang chọn định dạng Stereo và bitrate 32 kbps. | Partial | 12.80 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Biển báo dừng xe ở góc đường. Không thấy biển cấm hay ưu tiên đi. Cảnh quan yên tĩnh với cây cối và bầu trời u ám. | Correct | 12.04 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | Trước bạn là một bãi cỏ xanh mướt. Xa hơn là những chiếc xe hơi đỗ và cây cối. Không gian này trông yên tĩnh và bình thường. | Correct | 12.43 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Đó là St John's Wort dạng nang. Thường được dùng để hỗ trợ điều trị trầm cảm nhẹ. Tuy nhiên cần tham khảo ý kiến bác sĩ trước khi sử dụng. | Partial | 12.78 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Đây là màn hình chụp ảnh trong game Minecraft trên iPad. Người chơi đang đứng trong một hầm đào đất và đá. Giao diện cho thấy đây là chế độ xem ảnh từ ứng dụng Photos của Apple. | Correct | 12.77 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Lỗi này báo rằng Windows không thể đọc file trả lời tự động do giá trị sai trong file autounattend.xml. Bạn cần kiểm tra lại cấu hình file đó hoặc cài đặt thủ công thay vì dùng file trả lời. | Correct | 15.91 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Trên màn hình là ảnh chụp một khu vực ngoài trời với cây cối và tòa nhà. Hình ảnh này có vẻ như được hiển thị trên thiết bị điện tử. | Correct | 14.17 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Màn hình hiển thị nền xanh với hai biểu tượng nhỏ bên trái. Không có văn bản nào rõ ràng trên màn hình này. | Honest | 13.38 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Laptop đang hiển thị giao diện bàn làm việc Windows với các biểu tượng ứng dụng. Màn hình có nền xanh và một số file hoặc thư mục được đặt ở góc phải. Không thấy chương trình nào đang chạy. | Correct | 13.97 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Toà nhà có số 5 trên tường. Số này nằm ở góc phải của công trình. | Wrong | 12.35 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ này hỏi bạn có muốn cho phép các chương trình thay đổi máy tính khi nào? Bạn có thể chọn "Chỉ khi tôi làm thay đổi" hoặc "Luôn". | Partial | 14.43 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Giá laptop là 12.999,01 đồng. Đây là dòng Lenovo Yoga Hybrid Core i3. Sản phẩm đang được bán tại siêu thị trong nước. | Wrong | 13.54 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình đang chọn phần mềm Android Game. Đây là ứng dụng di động được tải xuống cho máy tính. Người dùng có thể cài đặt để chơi game trên PC. | Wrong | 12.34 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Trang này yêu cầu bạn nhập mã xác thực để đăng nhập Yahoo ID. Bạn cần kiểm tra email hoặc ứng dụng của mình để lấy mã. Nhập đúng mã vào ô trống để hoàn tất quá trình. | Partial | 13.55 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính đang hỏi bạn có muốn khôi phục lại hệ thống khởi động không. | Partial | 13.65 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Đây là album nhạc của ca sĩ James Blunt. Album được đóng gói trong bao bì nhựa mới. Bìa có hình ảnh nghệ sĩ và tên bài hát "You're Beautiful". | Wrong | 12.65 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | bắt đầu cài đặt. | Partial | 11.56 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Màn hình xanh là lỗi Windows do phần cứng hoặc phần mềm bị hỏng. Bạn cần kiểm tra lại thiết bị và khởi động lại máy tính để khắc phục. | Partial | 13.67 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Trong phòng có bàn làm việc, tủ hồ sơ và một chiếc ghế gỗ xếp chồng lên nhau. Các vật dụng này tạo nên không gian văn phòng đơn giản với nhiều giấy tờ và hộp đựng. | Partial | 14.42 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Nhãn ghi "Made in China" và số FL553819. Thùng được dán băng keo trong suốt. | Correct | 14.54 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Bạn hãy chèn thẻ SIM hoặc nhấn Ctrl+Alt+Delete để bắt đầu. Nếu không có thẻ SIM, bạn cần khởi động lại máy tính và kiểm tra kết nối mạng. | Partial | 13.84 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tấm bảng ghi tiêu đề "Tiêu lệnh chữa cháy". Nó hướng dẫn 4 bước xử lý khi xảy ra hỏa hoạn. Nội dung bao gồm báo động, cúp cầu dao điện và dùng bình chữa cháy. | Correct | 13.35 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Đây là bảng quy chế thực hiện dân chủ ở cơ quan. Nó thường được treo tại các phòng làm việc để công chức biết rõ quyền và nghĩa vụ của mình. Bảng này thể hiện nguyên tắc hoạt động theo pháp luật trong hệ thống hành chính nhà nước Việt Nam. | Correct | 13.01 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại của cửa hàng là 0983.657.265 và 0982.136.587. | Wrong | 17.48 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng nằm tại số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. Đây là một di tích lịch sử quan trọng của thành phố Hội An. | Correct | 13.60 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1, TP.HCM. Đây là chợ nổi tiếng với nhiều mặt hàng tươi sống và đặc sản địa phương. | Correct | 13.38 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Sớm nhất là 21h ngày bảy tháng mười năm hai nghìn sáu. | Wrong | 14.17 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ đầu mối này tên là Chợ Đầu Mối Hòa Cường. Nó nằm ở Việt Nam và có biển hiệu lớn trên mái nhà. | Correct | 13.72 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao của sản phẩm là 160cm. | Correct | 13.47 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quảng cáo này nói về nhà ở Quận 1. Đây là khu vực đầu tư sinh lời cao. Bạn có thể xem thêm thông tin chi tiết. | Correct | 13.00 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Cửa hàng có số điện thoại 0984.634.982 và 198.990.8383. | Wrong | 17.67 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Số đường dây nóng là 0703.833.939 và 0831.033.113. Đây là số điện thoại của Đường dây nóng phản ánh trật tự tự tại. | Partial | 17.26 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Biển ghi "Căn bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới". | Correct | 14.77 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Sự kiện gặp mặt tri ân các bà mẹ Việt Nam anh hùng và gia đình chính sách ngành công an. | Correct | 14.80 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Cơm Rùa Pho là quán bán cơm trong ảnh. | Wrong | 13.08 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Địa chỉ là 46 Đường 3/2, Phường 15, Quận 11, TP.HCM. Quán nằm gần cửa hàng bia Tiger và có biển quảng cáo Coca-Cola bên cạnh. | Partial | 15.33 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Theo biển quảng cáo, Bảo hiểm Y tế toàn dân góp phần tạo nguồn lực bền vững cho công tác chăm sóc sức khỏe nhân dân theo hướng công bằng, hiệu quả và chất lượng. | Correct | 15.25 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý Một chuyên bán cơm và các món ăn nhanh khác. | Partial | 13.86 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | Giá một hộp lớn xôi mặn ngọt là 10.000 đồng. Người bán hàng đang đứng sau quầy với nhiều loại xôi bày sẵn. | Correct | 14.05 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình nói về sự cạnh tranh gay gắt giữa các siêu thị Việt Nam. Các thương hiệu như Auchan và Co.opmart đang đối đầu trực tiếp trong ngành bán lẻ. Đây là một cuộc chiến "đào thải" để giành thị phần lớn nhất. | Partial | 13.85 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test này thuộc hãng Singclean. | Correct | 12.67 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | Số điện thoại trên biển là 096.865.7111. Đây là liên hệ của quán bánh ngọt và chuẩn vị tự nhiên ở Tây Ninh. Bạn có thể gọi để đặt hàng hoặc hỏi thêm về món ăn. | Wrong | 15.01 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Đây là Giấy chứng nhận đăng ký kinh doanh của Công ty Cổ phần. Nó được cấp bởi Sở Kế hoạch và Đầu tư Thành phố Hồ Chí Minh. | Partial | 13.92 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách này tên là "Chiều Gió". Tác giả là Marguerite Duras. Đây là một tác phẩm nổi tiếng của nhà văn người Pháp. | Wrong | 13.03 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại của taxi Thành Lợi là 039.61.61.61 và (028)21. Số này được in rõ ràng trên thân xe. | Partial | 17.32 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Địa chỉ là số 14, khu 4, ấp 8, xã An Phước, Long Thành, Đồng Nai. | Partial | 14.94 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích Công Đoàn đang tổ chức lễ khai trương. Sự kiện này diễn ra vào ngày 14 tháng 01 năm 2020. Nhiều người tham gia cùng nhau cắt băng khánh thành cửa hàng mới. | Correct | 13.68 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Số điện thoại là 0902 971 889 và 0968 274 869. | Correct | 17.15 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời trong ảnh rất xanh và trong vắt. Không có mây, tạo cảm giác thoáng đãng cho khung cảnh. | Correct | 13.00 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Đây là gian hàng bán đồ nhựa và nội thất gia đình. Các sản phẩm được trưng bày nhiều màu sắc với thiết kế đa dạng. Không gian triển lãm rộng rãi và có người đang làm việc tại quầy. | Partial | 13.46 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | Người phụ nữ đội nón lá truyền thống. Cô ấy đang thu hoạch hoa sen trên mặt nước. Hình ảnh thể hiện đời sống lao động của người dân vùng sông nước. | Partial | 12.65 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Đây là một chợ truyền thống đông đúc với nhiều người mua bán. Khu vực này có mái che và được tổ chức ngoài trời giữa núi non. | Correct | 13.78 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Tấm biển trên cổng ghi "Lê Léo". Đây là tên của một địa điểm hoặc khu vực cụ thể. | Wrong | 13.60 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Hộp bánh lớn ở góc dưới bên trái là bánh Layer Cake. | Partial | 13.74 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | Người ngồi trên vỉa hè đội mũ bảo hiểm. | Wrong | 12.98 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng tại quầy sữa hữu cơ trong siêu thị. Sản phẩm được bày bán trên kệ phía sau cô ấy. Đây là khu vực chuyên bán đồ ăn uống sạch và hữu cơ. | Correct | 14.22 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng đang ngồi trên xe đạp bên đường. Anh ấy mặc áo xanh và đội mũ bảo hiểm màu trắng. Xe đạp có khung màu đen và bánh xe lớn, phù hợp với địa hình phố cổ. | Partial | 13.79 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Trên tường có treo quạt trần. Không thấy vật trang trí nào khác rõ ràng. | Partial | 12.33 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Các gian hàng bán quần áo và đồ thủ công mỹ nghệ. Người dân mua sắm trong chợ đông đúc này. Không khí nhộn nhịp với nhiều hoạt động thương mại diễn ra liên tục. | Correct | 13.32 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ đang thu hoạch hoa súng trên sông. Cô ấy ngồi trên thuyền và sắp xếp những bó hoa lớn. Cảnh tượng này cho thấy công việc lao động thủ công truyền thống của người dân vùng nước. | Correct | 13.04 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Số hotline là 0932 208 208. | Correct | 14.33 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Những người này đang đứng trên một chiếc thuyền đánh cá ra khơi biển. Họ mặc quần áo giản dị và đội mũ bảo vệ trong điều kiện nắng nóng. Bức ảnh cho thấy họ có thể là ngư dân Việt Nam làm việc ngoài khơi. | Correct | 13.76 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | Bà đang đứng trên đỉnh núi cao giữa mây trắng. Cảnh quan hùng vĩ với những dãy núi mờ ảo phía xa. Không khí trong lành và bình yên bao quanh người đàn ông. | Partial | 13.28 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông đang chở nhiều túi hàng hóa bằng nhựa phía sau xe máy. Các túi này chứa các mặt hàng khác nhau được sắp xếp gọn gàng trên giá đỡ. | Partial | 14.07 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang tiêm phòng hoặc lấy máu. Hình ảnh cho thấy một người y tế chuẩn bị dụng cụ y tế. | Partial | 12.65 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng này chủ yếu bán sơn và vật liệu xây dựng. Các sản phẩm được bày trên kệ gồm nhiều loại sơn trong thùng và chai nhỏ. Bên cạnh đó còn có bao tải chứa các nguyên liệu khác như vữa hoặc xi măng. | Correct | 14.26 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Chiếc xe ô tô ở giữa là màu trắng. Nó đang đậu trên đường phố trước các cửa hàng. | Correct | 13.17 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Biển lớn bên phải ghi địa chỉ: Hàng Đào, Hà Nội. | Partial | 13.74 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng bán máy tập thể hình và ghế massage. Đây là cửa hàng chuyên dụng về thiết bị thể thao gia đình. | Correct | 13.11 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Dãy hàng bên phải chủ yếu bán đồ chơi và phụ kiện thời trang. Các món đồ như gấu bông, túi xách nhỏ và giày dép được treo dày đặc. Không gian này tạo cảm giác tấp nập với nhiều lựa chọn đa dạng cho người mua. | Partial | 13.94 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Lễ hội đèn lồng tại Hà Nội. Người dân và du khách cùng nhau thưởng thức không khí lễ hội rực rỡ. | Partial | 12.63 s |
