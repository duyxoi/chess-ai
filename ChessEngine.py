"""
Tệp này chịu trách nhiệm lưu trữ tất cả thông tin về trạng thái hiện tại
của ván cờ. Đồng thời, chịu trách nhiệm xác định các nước đi hợp lệ tại
trạng thái hiện tại. Và nó sẽ lưu giữ nhật ký nước đi.
"""


class GameState:
    def __init__(self):
        # đây là biểu diễn 2 chiều của bàn cờ từ góc nhìn của quân trắng
        # để tăng tốc độ, chúng ta có thể sử dụng thư viện numpy thay thế
        # cách biểu diễn khá dễ dàng:
        # ký tự đầu tiên là về màu quân cờ: b = đen, w = trắng
        # và ký tự thứ hai là ký hiệu tiêu chuẩn của quân cờ:
        # K = Vua, Q = Hậu, R = Xe, B = Tượng, N = Mã, p = Tốt
        # cuối cùng, "--" là cho các ô trống
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],  # hàng 8
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],  # hàng 7
            ["--", "--", "--", "--", "--", "--", "--", "--"],  # hàng 6
            ["--", "--", "--", "--", "--", "--", "--", "--"],  # hàng 5
            ["--", "--", "--", "--", "--", "--", "--", "--"],  # hàng 4
            ["--", "--", "--", "--", "--", "--", "--", "--"],  # hàng 3
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],  # hàng 2
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],  # hàng 1
        ]

        self.whiteToMove = True
        self.moveLog = []  # Các đối tượng nước đi
        self.moveFunctions = {
            "p": self.getPawnMove,
            "N": self.getKnightMove,
            "B": self.getBishopMove,
            "R": self.getRockMove,
            "Q": self.getQueenMove,
            "K": self.getKingMove,
        }
        # để theo dõi vị trí của các vua vì:
        # nhập thành, chiếu, chiếu hết và hòa cờ
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        self.checkmate = False
        self.stalemate = False
        # các tọa độ nơi có thể bắt tốt qua đường
        self.enpassantPossible = ()
        self.enpassantPossibleLog = [self.enpassantPossible]
        self.currentCastlingRights = CastleRights(True, True, True, True)
        self.castleRightLog = [
            CastleRights(
                self.currentCastlingRights.wks,
                self.currentCastlingRights.bks,
                self.currentCastlingRights.wqs,
                self.currentCastlingRights.bqs,
            )
        ]

    """
    Hàm này nhận một nước đi làm tham số và thực hiện nó
    Lưu ý: điều này sẽ không hoạt động tốt lắm đối với nhập thành, phong cấp tốt và bắt tốt qua đường
    """

    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        # ghi lại nước đi, để chúng ta có thể hoàn tác sau hoặc in PNG cho trò chơi
        self.moveLog.append(move)
        self.whiteToMove = not self.whiteToMove  # đổi lượt
        # cập nhật vị trí của cả hai vua sau khi thực hiện một nước đi
        if move.pieceMoved == "wK":
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == "bK":
            self.blackKingLocation = (move.endRow, move.endCol)
        # về phong cấp tốt, chúng ta sẽ xem xét phong cấp hậu trước:
        if move.isPawnPromotion:
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + "Q"
        # về nước đi bắt tốt qua đường
        if move.isEnpassantMove:
            self.board[move.startRow][move.endCol] = "--"  # bắt tốt
        # cập nhật biến enpassantPossible
        # chỉ cho nước đi tốt 2 ô
        if move.pieceMoved[1] == "p" and abs(move.startRow - move.endRow) == 2:
            self.enpassantPossible = ((move.startRow + move.endRow) // 2, move.startCol)
        else:
            self.enpassantPossible = ()
        # về nhập thành
        if move.isCastleMove:
            # chúng ta cần kiểm tra xem nó nhập thành bên trái hay bên phải
            if move.endCol - move.startCol == 2:  # sang phải: nhập thành cánh vua
                # sao chép xe vào ô mới
                self.board[move.endRow][move.endCol - 1] = self.board[move.endRow][
                    move.endCol + 1
                ]
                self.board[move.endRow][move.endCol + 1] = "--"  # xóa xe cũ
            elif move.endCol - move.startCol == -2:  # sang trái: nhập thành cánh hậu
                # sao chép xe vào ô mới
                self.board[move.endRow][move.endCol + 1] = self.board[move.endRow][
                    move.endCol - 2
                ]
                self.board[move.endRow][move.endCol - 2] = "--"  # xóa xe cũ
        # cập nhật enpassantPossibleLog
        self.enpassantPossibleLog.append(self.enpassantPossible)
        # cập nhật quyền nhập thành bất cứ khi nào đó là nước đi của xe hoặc vua
        self.updateCastlRights(move)
        self.castleRightLog.append(
            CastleRights(
                self.currentCastlingRights.wks,
                self.currentCastlingRights.bks,
                self.currentCastlingRights.wqs,
                self.currentCastlingRights.bqs,
            )
        )

    """ hoàn tác nước đi cuối cùng được thực hiện trên bàn cờ """

    def undoMove(self):
        # trước tiên hãy đảm bảo rằng có một nước đi để hoàn tác
        if len(self.moveLog) != 0:
            move = self.moveLog.pop()
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove  # đổi lượt
            # cập nhật vị trí của cả hai vua sau khi hoàn tác một nước đi
            if move.pieceMoved == "wK":
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == "bK":
                self.blackKingLocation = (move.startRow, move.startCol)
            # xóa trạng thái chiếu hết và hòa cờ
            self.checkmate = False
            self.stalemate = False
            # hoàn tác nước đi bắt tốt qua đường
            if move.isEnpassantMove:
                # chúng ta làm cho ô đích trống như ban đầu
                self.board[move.endRow][move.endCol] = "--"
                self.board[move.startRow][move.endCol] = move.pieceCaptured
            self.enpassantPossibleLog.pop()
            self.enpassantPossible = self.enpassantPossibleLog[-1]
            # hoàn tác quyền nhập thành
            # trước tiên loại bỏ các quyền nhập thành mới từ nước đi chúng ta đang hoàn tác
            self.castleRightLog.pop()
            # sau đó đặt currentCastlingRights thành cái cuối cùng chúng ta có trong danh sách nhật ký
            newRights = self.castleRightLog[-1]
            self.currentCastlingRights = CastleRights(
                newRights.wks, newRights.bks, newRights.wqs, newRights.bqs
            )
            # hoàn tác nước đi nhập thành
            if move.isCastleMove:
                # chúng ta cần kiểm tra xem nó nhập thành bên trái hay bên phải
                if move.endCol - move.startCol == 2:  # sang phải: nhập thành cánh vua
                    # sao chép xe về ô bắt đầu của nó
                    self.board[move.endRow][move.endCol + 1] = self.board[move.endRow][
                        move.endCol - 1
                    ]
                    # xóa xe đã nhập thành
                    self.board[move.endRow][move.endCol - 1] = "--"
                elif (
                    move.endCol - move.startCol == -2
                ):  # sang trái: nhập thành cánh hậu
                    # sao chép xe về ô bắt đầu của nó
                    self.board[move.endRow][move.endCol - 2] = self.board[move.endRow][
                        move.endCol + 1
                    ]
                    # xóa xe đã nhập thành
                    self.board[move.endRow][move.endCol + 1] = "--"
            # hoàn tác chiếu hết và hòa cờ
            self.checkmate = False
            self.stalemate = False

    """ cập nhật quyền nhập thành dựa trên một nước đi """

    def updateCastlRights(self, move):
        # kiểm tra xem vua đã di chuyển hay xe đã di chuyển
        if move.pieceMoved == "wK":
            self.currentCastlingRights.wks = False
            self.currentCastlingRights.wqs = False
        elif move.pieceMoved == "bK":
            self.currentCastlingRights.bks = False
            self.currentCastlingRights.bqs = False
        elif move.pieceMoved == "wR":
            if move.startRow == 7:
                if move.startCol == 0:  # xe trắng bên trái
                    self.currentCastlingRights.wqs = False
                if move.startCol == 7:  # xe trắng bên phải
                    self.currentCastlingRights.wks = False
        elif move.pieceMoved == "bR":
            if move.startRow == 0:
                if move.startCol == 0:  # xe đen bên trái
                    self.currentCastlingRights.bqs = False
                if move.startCol == 7:  # xe đen bên phải
                    self.currentCastlingRights.bks = False
        # kiểm tra xem xe có bị bắt không
        if move.pieceCaptured == "wR":
            if move.endRow == 7:
                if move.endCol == 0:
                    self.currentCastlingRights.wqs = False
                elif move.endCol == 7:
                    self.currentCastlingRights.wks = False
        elif move.pieceCaptured == "bR":
            if move.endRow == 0:
                if move.endCol == 0:
                    self.currentCastlingRights.bqs = False
                elif move.endCol == 7:
                    self.currentCastlingRights.bks = False

    """ tất cả các nước đi có tính đến cả việc vua bị chiếu """

    def getValidMoves(self):
        tempEnpassantPossible = self.enpassantPossible
        tempCastleRights = CastleRights(
            self.currentCastlingRights.wks,
            self.currentCastlingRights.bks,
            self.currentCastlingRights.wqs,
            self.currentCastlingRights.bqs,
        )
        # giải pháp dễ dàng, nhưng không hiệu quả là:
        # 1. hãy tạo tất cả các nước đi có thể và không lo lắng về trạng thái của vua
        moves = self.getAllPossibleMoves()
        # 2. đối với mỗi nước đi tìm được, thực hiện nước đi đó
        # khi xóa khỏi danh sách, hãy đi ngược lại :)
        for i in range(len(moves) - 1, -1, -1):
            self.makeMove(moves[i])
            # 3. tạo tất cả các nước đi của đối thủ
            # 4. đối với mỗi nước đi đó, kiểm tra xem chúng có tấn công vua của bạn không
            # chúng ta cần điều này vì makeMove() đã đổi người chơi một lần
            self.whiteToMove = not self.whiteToMove
            if self.inCheck():
                # 5. nếu có, đó không phải là nước đi hợp lệ
                moves.remove(moves[i])
            # chúng ta cần điều này để trả lại mọi thứ như trước
            self.whiteToMove = not self.whiteToMove
            self.undoMove()
        # chúng ta có chiếu hết |:) hay hòa cờ (:| không
        if len(moves) == 0:
            if self.inCheck():
                self.checkmate = True
            else:
                self.stalemate = True
        else:
            self.checkmate = False
            self.stalemate = False
        # để tạo các nước đi nhập thành
        if self.whiteToMove:
            self.getCastleMoves(
                self.whiteKingLocation[0], self.whiteKingLocation[1], moves
            )
        else:
            self.getCastleMoves(
                self.blackKingLocation[0], self.blackKingLocation[1], moves
            )
        self.enpassantPossible = tempEnpassantPossible
        self.currentCastlingRights = tempCastleRights
        return moves

    """ để xác định xem người chơi hiện tại có bị chiếu không """

    def inCheck(self):
        if self.whiteToMove:
            return self.squareUnderAttack(
                self.whiteKingLocation[0], self.whiteKingLocation[1]
            )
        else:
            return self.squareUnderAttack(
                self.blackKingLocation[0], self.blackKingLocation[1]
            )

    """ để xác định xem kẻ địch có thể tấn công ô (r, c) không """

    def squareUnderAttack(self, r, c):
        # trước tiên chuyển sang nước đi của đối thủ
        self.whiteToMove = not self.whiteToMove
        # tạo tất cả các nước đi của nó
        oppMoves = self.getAllPossibleMoves()
        self.whiteToMove = not self.whiteToMove  # đổi lượt trở lại
        # kiểm tra xem bất kỳ nước đi nào trong số đó có tấn công vị trí vua của tôi không
        for move in oppMoves:
            if move.endRow == r and move.endCol == c:  # bây giờ vua của tôi bị tấn công
                # lưu ý: chúng ta đã thực hiện nước đi ở phần phụ trợ của mình, vì vậy không cần hoàn tác Move()
                return True
        return False  # không có nước đi nào của đối thủ sẽ tấn công vua của tôi

    """ tất cả các nước đi mà không xem xét chiếu """

    def getAllPossibleMoves(self):
        moves = []
        for r in range(len(self.board)):  # số hàng
            # số cột trong một hàng nhất định
            for c in range(len(self.board[r])):
                turn = self.board[r][c][0]  # màu quân cờ
                if (turn == "w" and self.whiteToMove) or (
                    turn == "b" and not self.whiteToMove
                ):
                    piece = self.board[r][c][1]  # loại quân cờ
                    # tạo tất cả các nước đi hợp lệ có thể cho mỗi quân cờ
                    # một phiên bản tốt hơn của câu lệnh if
                    self.moveFunctions[piece](r, c, moves)
        return moves

    """ tất cả các nước đi cho một tốt nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getPawnMove(self, r, c, moves):
        if self.whiteToMove:  # nước đi tốt trắng
            if self.board[r - 1][c] == "--":  # ô phía trước tốt trống
                # startSquare, endSquare, board
                moves.append(Move((r, c), (r - 1, c), self.board))
                # kiểm tra xem có thể tiến 2 ô trong nước đi đầu tiên không
                if r == 6 and self.board[r - 2][c] == "--":
                    moves.append(Move((r, c), (r - 2, c), self.board))
            if c - 1 >= 0:  # không đi ra ngoài bàn cờ từ bên trái :)
                if (
                    self.board[r - 1][c - 1][0] == "b"
                ):  # có một quân địch để bắt
                    moves.append(Move((r, c), (r - 1, c - 1), self.board))
                elif (r - 1, c - 1) == self.enpassantPossible:
                    moves.append(
                        Move((r, c), (r - 1, c - 1), self.board, isEnpassantMove=True)
                    )
            if c + 1 <= 7:  # không đi ra ngoài bàn cờ từ bên phải :)
                if (
                    self.board[r - 1][c + 1][0] == "b"
                ):  # có một quân địch để bắt
                    moves.append(Move((r, c), (r - 1, c + 1), self.board))
                elif (r - 1, c + 1) == self.enpassantPossible:
                    moves.append(
                        Move((r, c), (r - 1, c + 1), self.board, isEnpassantMove=True)
                    )

        else:  # nước đi tốt đen
            if self.board[r + 1][c] == "--":  # ô phía trước tốt trống
                # startSquare, endSquare, board
                moves.append(Move((r, c), (r + 1, c), self.board))
                # kiểm tra xem có thể tiến 2 ô trong nước đi đầu tiên không
                if r == 1 and self.board[r + 2][c] == "--":
                    moves.append(Move((r, c), (r + 2, c), self.board))
            if c - 1 >= 0:  # không đi ra ngoài bàn cờ từ bên trái :)
                if (
                    self.board[r + 1][c - 1][0] == "w"
                ):  # có một quân địch để bắt
                    moves.append(Move((r, c), (r + 1, c - 1), self.board))
                elif (r + 1, c - 1) == self.enpassantPossible:
                    moves.append(
                        Move((r, c), (r + 1, c - 1), self.board, isEnpassantMove=True)
                    )
            if c + 1 <= 7:  # không đi ra ngoài bàn cờ từ bên phải :)
                if (
                    self.board[r + 1][c + 1][0] == "w"
                ):  # có một quân địch để bắt
                    moves.append(Move((r, c), (r + 1, c + 1), self.board))
                elif (r + 1, c + 1) == self.enpassantPossible:
                    moves.append(
                        Move((r, c), (r + 1, c + 1), self.board, isEnpassantMove=True)
                    )

        # phong cấp tốt sẽ được thêm sau..

    """ tất cả các nước đi cho một mã nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getKnightMove(self, r, c, moves):
        # logic ở đây hơi khác so với xe hoặc tượng
        # vì mã là quân cờ tầm ngắn
        # biểu diễn (hàng, cột) cho 8 nước đi có thể
        knightMoves = (
            (-1, -2),
            (-1, 2),
            (-2, -1),
            (-2, 1),
            (1, -2),
            (1, 2),
            (2, -1),
            (2, 1),
        )
        allyColor = "w" if self.whiteToMove else "b"
        for m in knightMoves:
            endRow = r + m[0]
            endCol = c + m[1]
            if 0 <= endRow < 8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    moves.append(Move((r, c), (endRow, endCol), self.board))

    """ tất cả các nước đi cho một tượng nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getBishopMove(self, r, c, moves):
        # biểu diễn (hàng, cột) cho 4 nước đi chéo
        directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
        enemyColor = "b" if self.whiteToMove else "w"
        for d in directions:
            for i in range(1, 8):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if (
                    0 <= endRow < 8 and 0 <= endCol < 8
                ):  # xe vẫn sẽ ở trên bàn cờ :)
                    endPiece = self.board[endRow][endCol]
                    if endPiece == "--":
                        # ô trống, vì vậy chúng ta có thể đến đó và kiểm tra \
                        # nếu chúng ta có thể đến nhiều ô hơn sau đó
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    elif endPiece[0] == enemyColor:
                        # đó là kẻ địch của chúng ta, vì vậy chúng ta vẫn có thể bắt
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        # nhưng nếu chúng ta phải bắt, thì chúng ta không thể kiểm tra thêm nước đi
                        # theo hướng đó
                        break
                    else:
                        # quân đồng minh cản đường, vì vậy chúng ta không thể kiểm tra hướng đó nữa
                        break
                else:  # chúng ta không thể đi ra ngoài bàn cờ
                    break

    """ tất cả các nước đi cho một xe nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getRockMove(self, r, c, moves):
        # biểu diễn (hàng, cột)
        # và từ góc nhìn của quân trắng, xe có thể di chuyển:
        # lên, trái, xuống, phải
        directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
        enemyColor = "b" if self.whiteToMove else "w"
        for d in directions:
            for i in range(1, 8):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if (
                    0 <= endRow < 8 and 0 <= endCol < 8
                ):  # xe vẫn sẽ ở trên bàn cờ :)
                    endPiece = self.board[endRow][endCol]
                    if endPiece == "--":
                        # ô trống, vì vậy chúng ta có thể đến đó và kiểm tra \
                        # nếu chúng ta có thể đến nhiều ô hơn sau đó
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    elif endPiece[0] == enemyColor:
                        # đó là kẻ địch của chúng ta, vì vậy chúng ta vẫn có thể bắt
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                        # nhưng nếu chúng ta phải bắt, thì chúng ta không thể kiểm tra thêm nước đi
                        # theo hướng đó
                        break
                    else:
                        # quân đồng minh cản đường, vì vậy chúng ta không thể kiểm tra hướng đó nữa
                        break
                else:  # chúng ta không thể đi ra ngoài bàn cờ
                    break

    """ tất cả các nước đi cho một hậu nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getQueenMove(self, r, c, moves):
        # vì hậu có sức mạnh của cả xe và tượng
        # điều đó làm cho mã dễ dàng hơn nhiều
        self.getBishopMove(r, c, moves)
        self.getRockMove(r, c, moves)

    """ tất cả các nước đi cho một vua nằm ở hàng:r và cột:c
    sau đó nước đi này vào danh sách """

    def getKingMove(self, r, c, moves):
        kingMoves = (
            (-1, 0),
            (0, -1),
            (1, 0),
            (0, 1),  # từ xe
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        )  # từ tượng
        allyColor = "w" if self.whiteToMove else "b"
        for i in range(8):
            endRow = r + kingMoves[i][0]
            endCol = c + kingMoves[i][1]
            if 0 <= endRow < 8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    moves.append(Move((r, c), (endRow, endCol), self.board))
        # self.getCastleMoves(r, c, moves, allyColor)

    """ tạo tất cả các nước đi nhập thành hợp lệ cho vua (r, c) và thêm chúng vào danh sách các nước đi """

    def getCastleMoves(self, r, c, moves):
        # 1. kiểm tra xem vua có bị chiếu không vì vua không thể thoát chiếu bằng cách nhập thành
        if self.squareUnderAttack(r, c):
            return
        # 2. kiểm tra xem các ô giữa vua và xe có trống không
        # 3. kiểm tra xem bất kỳ ô nào trong số đó có bị tấn công không
        if (self.whiteToMove and self.currentCastlingRights.wks) or (
            not self.whiteToMove and self.currentCastlingRights.bks
        ):
            self.getKingSideCastleMoves(r, c, moves)
        if (self.whiteToMove and self.currentCastlingRights.wqs) or (
            not self.whiteToMove and self.currentCastlingRights.bqs
        ):
            self.getQueenSideCastleMoves(r, c, moves)

    def getKingSideCastleMoves(self, r, c, moves):
        if self.board[r][c + 1] == "--" and self.board[r][c + 2] == "--":
            if not self.squareUnderAttack(r, c + 1) and not self.squareUnderAttack(
                r, c + 2
            ):
                moves.append(Move((r, c), (r, c + 2), self.board, isCastleMove=True))

    def getQueenSideCastleMoves(self, r, c, moves):
        if (
            self.board[r][c - 1] == "--"
            and self.board[r][c - 2] == "--"
            and self.board[r][c - 3] == "--"
        ):
            # chúng ta chỉ cần kiểm tra xem các ô mà vua di chuyển qua có bị tấn công không
            # không phải ô của xe hoặc ô thứ ba ở cánh hậu đó
            if not self.squareUnderAttack(r, c - 1) and not self.squareUnderAttack(
                r, c - 2
            ):
                moves.append(Move((r, c), (r, c - 2), self.board, isCastleMove=True))


class CastleRights:
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs


class Move:
    ranksToRows = {"1": 7, "2": 6, "3": 5, "4": 4, "5": 3, "6": 2, "7": 1, "0": 0}

    rowsToRanks = {v: k for k, v in ranksToRows.items()}

    fileToCols = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4, "f": 5, "g": 6, "h": 7}

    colsToFiles = {v: k for k, v in fileToCols.items()}

    def __init__(
        self, startSq, endSq, board, isEnpassantMove=False, isCastleMove=False
    ):
        self.startRow, self.startCol = startSq
        self.endRow, self.endCol = endSq
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]

        # nước đi bắt tốt qua đường
        self.isEnpassantMove = isEnpassantMove
        if self.isEnpassantMove:
            self.pieceCaptured = "wp" if self.pieceMoved == "bp" else "bp"

        # nước đi phong cấp tốt
        self.isPawnPromotion = (self.pieceMoved == "wp" and self.endRow == 0) or (
            self.pieceMoved == "bp" and self.endRow == 7
        )

        # nước đi nhập thành
        self.isCastleMove = isCastleMove

        # xem nước đi có phải là nước bắt quân hay không
        self.isCapture = self.pieceCaptured != "--"

        # một ID duy nhất cho mỗi nước đi trong khoảng từ 0 đến 7777
        self.moveID = (
            self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol
        )
        # print(self.moveID) # để gỡ lỗi

    """ ghi đè phương thức equals: có thể giống như hàm tạo sao chép hoặc di chuyển """

    def __eq__(self, other):
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False

    def getChessNotation(self):
        # điều này có thể được sửa đổi để trở thành một ký hiệu cờ vua thực tế hơn
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(
            self.endRow, self.endCol
        )

    def getRankFile(self, r, c):
        return self.colsToFiles[c] + self.rowsToRanks[r]

    def __str__(self):
        # nước đi nhập thành
        if self.isCastleMove:
            return "O-O" if self.endCol == 6 else "O-O-O"
        endSquare = self.getRankFile(self.endRow, self.endCol)
        # nước đi tốt, bắt quân, phong cấp
        if self.pieceMoved[1] == "p":
            if self.isCapture:
                return self.colsToFiles[self.startCol] + "x" + endSquare
            else:
                return endSquare
        # TODO thêm phong cấp, dấu + cho chiếu, # cho chiếu hết và hai quân cờ có thể di chuyển đến cùng một ô
        # các nước đi quân cờ khác, bắt quân
        moveString = self.pieceMoved[1]
        if self.isCapture:
            moveString += "x"
        return moveString + endSquare
