import random

# Giá trị vật chất cho mỗi quân cờ
pieceScore = {"K": 0, "Q": 10, "R": 5, "B": 3, "N": 3, "p": 1}

# Bảng điểm vị trí quân cờ (từ góc nhìn của quân trắng, giai đoạn giữa ván cờ)
knightScores = [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, 2, 2, 2, 2, 2, 2, 1],
    [1, 2, 3, 3, 3, 3, 2, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 2, 3, 3, 3, 3, 2, 1],
    [1, 2, 2, 2, 2, 2, 2, 1],
    [1, 1, 1, 1, 1, 1, 1, 1],
]

bishopScores = [
    [4, 3, 2, 1, 1, 2, 3, 4],
    [3, 4, 3, 2, 2, 3, 4, 3],
    [2, 3, 4, 3, 3, 4, 3, 2],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [2, 3, 4, 3, 3, 4, 3, 2],
    [3, 4, 3, 2, 2, 3, 4, 3],
    [4, 3, 2, 1, 1, 2, 3, 4],
]

queenScores = [
    [1, 1, 1, 3, 1, 1, 1, 1],
    [1, 2, 3, 3, 3, 1, 1, 1],
    [1, 4, 3, 3, 3, 4, 2, 1],
    [1, 2, 3, 3, 3, 2, 2, 1],
    [1, 2, 3, 3, 3, 2, 2, 1],
    [1, 4, 3, 3, 3, 4, 2, 1],
    [1, 1, 2, 3, 3, 1, 1, 1],
    [1, 1, 1, 3, 1, 1, 1, 1],
]

rookScores = [
    [4, 3, 4, 4, 4, 4, 3, 4],
    [4, 4, 4, 4, 4, 4, 4, 4],
    [1, 1, 2, 3, 3, 2, 1, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 1, 2, 3, 3, 2, 1, 1],
    [4, 4, 4, 4, 4, 4, 4, 4],
    [4, 3, 4, 4, 4, 4, 3, 4],
]

whitePawnScores = [
    [8, 8, 8, 8, 8, 8, 8, 8],
    [8, 8, 8, 8, 8, 8, 8, 8],
    [5, 6, 6, 7, 7, 6, 6, 5],
    [2, 3, 3, 5, 5, 3, 3, 2],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 1, 2, 3, 3, 2, 1, 1],
    [1, 1, 1, 0, 0, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0],
]

blackPawnScores = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 1, 1, 1],
    [1, 1, 2, 3, 3, 2, 1, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [2, 3, 3, 5, 5, 3, 3, 2],
    [5, 6, 6, 7, 7, 6, 6, 5],
    [8, 8, 8, 8, 8, 8, 8, 8],
]

# Ánh xạ quân cờ đến bảng điểm vị trí của chúng
piecePositionScores = {
    "N": knightScores,
    "B": bishopScores,
    "Q": queenScores,
    "R": rookScores,
    "bp": blackPawnScores,
    "wp": whitePawnScores,
}

# Các ô trung tâm để nhận điểm thưởng kiểm soát
centerSquares = [
    [0, 0, 0, 1, 1, 0, 0, 0],
    [0, 0, 1, 2, 2, 1, 0, 0],
    [0, 1, 2, 3, 3, 2, 1, 0],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [1, 2, 3, 4, 4, 3, 2, 1],
    [0, 1, 2, 3, 3, 2, 1, 0],
    [0, 0, 1, 2, 2, 1, 0, 0],
    [0, 0, 0, 1, 1, 0, 0, 0],
]

CHECKMATE = 1000
STALEMATE = 0
MAX_DEPTH = 3
nextMove = None


def findRandomMoves(validMoves):
    """Trả về một nước đi ngẫu nhiên từ các nước đi hợp lệ"""
    return validMoves[random.randint(0, len(validMoves) - 1)]


def findBestMoveMinMax(gs, validMoves, returnQueue):
    """Điểm vào cho AI để tìm nước đi tốt nhất"""
    global nextMove
    nextMove = None
    findMoveNegaMaxAlphaBeta(
        gs, validMoves, MAX_DEPTH, -CHECKMATE, CHECKMATE, 1 if gs.whiteToMove else -1
    )
    returnQueue.put(nextMove)


def orderMovesByMaterial(moves, gs):
    """
    Sắp xếp các nước đi bằng heuristic MVV-LVA (Nạn nhân giá trị nhất - Kẻ tấn công giá trị thấp nhất)
    Điều này cải thiện đáng kể hiệu quả của việc cắt tỉa alpha-beta
    """

    def mvv_lva_score(move):
        # Ưu tiên: bắt quân > không bắt quân
        if not move.isCapture:
            return -1000  # không bắt quân xếp cuối

        victim_value = pieceScore.get(move.pieceCaptured[1], 0) if move.pieceCaptured != "--" else 0
        attacker_value = pieceScore.get(move.pieceMoved[1], 0)

        # Nạn nhân giá trị nhất (giảm dần), kẻ tấn công giá trị thấp nhất (tăng dần)
        return victim_value * 10 - attacker_value

    return sorted(moves, key=mvv_lva_score, reverse=True)


def findMoveNegaMaxAlphaBeta(gs, validMoves, depth, alpha, beta, turnMultiplier):
    """
    Thuật toán Negamax với cắt tỉa alpha-beta và sắp xếp nước đi
    """
    global nextMove
    if depth == 0:
        return turnMultiplier * scoreBoard(gs)

    # Sắp xếp nước đi để cắt tỉa tốt hơn
    orderedMoves = orderMovesByMaterial(validMoves, gs)

    maxScore = -CHECKMATE
    for move in orderedMoves:
        gs.makeMove(move)
        nextMoves = gs.getValidMoves()
        score = -findMoveNegaMaxAlphaBeta(
            gs, nextMoves, depth - 1, -beta, -alpha, -turnMultiplier
        )
        if score > maxScore:
            maxScore = score
            if depth == MAX_DEPTH:
                nextMove = move
        gs.undoMove()
        if maxScore > alpha:
            alpha = maxScore
        if alpha >= beta:
            break  # Cắt tỉa beta
    return maxScore


def scoreBoard(gs):
    """
    Hàm đánh giá bàn cờ toàn diện sử dụng:
    - Đếm vật chất
    - Bảng điểm vị trí quân cờ
    - Cấu trúc tốt (tốt đã qua)
    - An toàn của vua
    - Kiểm soát trung tâm
    - Thưởng cặp tượng
    - Thưởng hoạt động/tấn công

    Điểm dương ủng hộ quân trắng, điểm âm ủng hộ quân đen
    """
    # Phát hiện chiếu hết/hòa cờ
    if gs.checkmate:
        return -CHECKMATE if gs.whiteToMove else CHECKMATE
    if gs.stalemate:
        return STALEMATE

    score = 0
    material_score = 0
    positional_score = 0
    pawn_score = 0
    safety_score = 0

    # Đếm tượng để nhận thưởng cặp tượng
    white_bishops = 0
    black_bishops = 0

    # Hệ số tỷ lệ bảng điểm vị trí quân cờ (được điều chỉnh cho sự tấn công)
    pos_scale = {
        "p": 0.15,
        "N": 0.4,
        "B": 0.35,
        "R": 0.15,
        "Q": 0.08,
    }

    # Đánh giá từng ô
    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square == "--":
                continue

            color = square[0]
            piece = square[1]

            # Giá trị vật chất
            material = pieceScore[piece]

            # Giá trị vị trí (với sự phản chiếu phù hợp cho quân đen)
            positional = 0
            if piece != "K":
                key = piece if piece != "p" else square  # 'wp' hoặc 'bp' cho tốt
                table = piecePositionScores.get(key)
                if table is not None:
                    # Phản chiếu hàng cho quân đen (trừ tốt có bảng riêng)
                    table_row = row if color == "w" else 7 - row
                    pos_value = table[table_row][col]
                    positional = pos_value * pos_scale.get(piece if piece != "p" else "p", 0.1)

            # Theo dõi cặp tượng
            if piece == "B":
                if color == "w":
                    white_bishops += 1
                else:
                    black_bishops += 1

            # Thưởng tốt đã qua
            pawn_bonus = 0
            if piece == "p":
                pawn_bonus = evaluatePassedPawn(gs, row, col, color)

            # An toàn của vua: phạt nếu vua bị lộ (quan trọng!)
            king_safety = 0
            if piece == "K":
                king_safety = evaluateKingSafety(gs, row, col, color)

            # Tích lũy điểm
            if color == "w":
                material_score += material
                positional_score += positional
                pawn_score += pawn_bonus
                safety_score += king_safety
            else:
                material_score -= material
                positional_score -= positional
                pawn_score -= pawn_bonus
                safety_score -= king_safety

    # Thưởng cặp tượng
    bishop_pair_bonus = 0.5
    if white_bishops >= 2:
        material_score += bishop_pair_bonus
    if black_bishops >= 2:
        material_score -= bishop_pair_bonus

    # Kiểm soát trung tâm
    center_control = evaluateCenterControl(gs)

    # Thưởng tấn công: thưởng cho các nước đi tấn công và các mối đe dọa
    aggression_bonus = evaluateAggression(gs)

    # Mobility bonus: more moves = more options = better
    mobility_bonus = evaluateMobility(gs)

    # Combine all factors with strategic weights
    # Cách tiếp cận cân bằng: đánh giá vật chất mạnh + tấn công vừa phải
    score = (
            material_score * 1.2 +  # Vật chất là QUAN TRỌNG NHẤT (tăng!)
            positional_score * 0.9 +  # Vị trí quan trọng hơn
            pawn_score * 1.0 +  # Tốt đã qua rất quan trọng
            safety_score * 0.7 +  # An toàn của vua quan trọng nhưng không quá mức
            center_control * 0.6 +  # Kiểm soát trung tâm giúp ích
            aggression_bonus * 0.6 +  # Tấn công vừa phải (trước đây là 1.2, quá cao!)
            mobility_bonus * 0.5  # Tính linh hoạt quan trọng
    )

    return score


def evaluatePassedPawn(gs, row, col, color):
    """
    Thưởng cho tốt đã qua (không có tốt địch cản trở trên cùng cột/cột liền kề)
    Tăng thưởng cho tốt càng gần vị trí phong cấp (tấn công hơn)
    """
    if color == "w":
        # Tốt trắng di chuyển lên (hàng giảm)
        for enemy_row in range(row - 1, -1, -1):
            for enemy_col in range(max(0, col - 1), min(8, col + 2)):
                if gs.board[enemy_row][enemy_col] == "bp":
                    return 0  # Không phải là tốt đã qua
        # Thưởng tăng khi tốt tiến lên (hệ số nhân tăng!)
        advance = 6 - row
        return 1.0 + (advance * 0.5)  # Trước đây: 0.5 + (advance * 0.3)
    else:
        # Tốt đen di chuyển xuống (hàng tăng)
        for enemy_row in range(row + 1, 8):
            for enemy_col in range(max(0, col - 1), min(8, col + 2)):
                if gs.board[enemy_row][enemy_col] == "wp":
                    return 0  # Không phải là tốt đã qua
        # Thưởng tăng khi tốt tiến về hàng 1
        advance = row - 1
        return 1.0 + (advance * 0.5)  # Trước đây: 0.5 + (advance * 0.3)


def evaluateKingSafety(gs, row, col, color):
    """
    Đánh giá an toàn của vua:
    - Phạt nếu vua quá lộ (ở trung tâm, không có lá chắn tốt)
    - Thưởng nếu vua được bảo vệ tốt (đã nhập thành)
    """
    penalty = 0

    # Kiểm tra xem vua đã nhập thành chưa (ước chừng: không ở vị trí ban đầu)
    if color == "w":
        castled = (row, col) != (7, 4)  # Vị trí ban đầu là (7, 4)
        pawn_shield = 0
        # Kiểm tra tốt ở phía trước vua (khu vực f2, g2, h2)
        if col >= 5:  # Cánh vua
            for pc in range(col, min(8, col + 2)):
                if gs.board[6][pc] in ["wp"]:
                    pawn_shield += 1
    else:
        castled = (row, col) != (0, 4)
        pawn_shield = 0
        # Kiểm tra tốt ở phía trước vua (phía quân đen)
        if col >= 5:
            for pc in range(col, min(8, col + 2)):
                if gs.board[1][pc] in ["bp"]:
                    pawn_shield += 1

    # Phạt vua chưa nhập thành ở giai đoạn giữa ván cờ (bị lộ)
    if not castled and row in [4, 5, 6, 7]:  # Vua quá gần trung tâm
        penalty = -1.0

    # Phạt vì thiếu lá chắn tốt
    if pawn_shield == 0 and not castled:
        penalty -= 0.5

    return penalty


def evaluateCenterControl(gs):
    """
    Thưởng cho việc kiểm soát các ô trung tâm (e4, d4, e5, d5)
    Tăng trọng số cho lối chơi trung tâm hơn
    """
    bonus = 0
    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square != "--":
                color = square[0]
                piece = square[1]
                # Tránh vua (đã được tính điểm) nhưng bây giờ bao gồm cả tốt
                if piece != "K":
                    center_value = centerSquares[row][col]
                    if center_value > 0:
                        # Tốt ở trung tâm được thưởng, tất cả các quân cờ đều được hưởng lợi
                        weight = 0.1 if piece == "p" else 0.08
                        if color == "w":
                            bonus += center_value * weight
                        else:
                            bonus -= center_value * weight
    return bonus


def evaluateAggression(gs):
    """
    Thưởng cho:
    - Tấn công quân cờ địch (đặc biệt là những quân có giá trị)
    - Kiểm soát các ô gần vua địch
    - Các nước đi bắt buộc (chiếu, bắt quân)
    """
    bonus = 0

    # Tìm tất cả các quân cờ của mình và thưởng nếu chúng tấn công quân cờ địch
    enemy_king_row = gs.blackKingLocation[0] if gs.whiteToMove else gs.whiteKingLocation[0]
    enemy_king_col = gs.blackKingLocation[1] if gs.whiteToMove else gs.whiteKingLocation[1]
    own_color = "w" if gs.whiteToMove else "b"

    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square != "--" and square[0] == own_color:
                piece = square[1]

                # Tấn công gần vua địch = tấn công
                distance_to_enemy_king = abs(row - enemy_king_row) + abs(col - enemy_king_col)
                if distance_to_enemy_king <= 3:  # Trong vòng 3 ô của vua địch
                    bonus += 0.2  # Thưởng cho sự gần gũi với vua địch

                # Phát triển về phía trước (tốt/mã/tượng tiến lên) = tấn công
                if piece in ["p", "N", "B"]:
                    if own_color == "w":
                        forward_bonus = (6 - row) * 0.1  # Trắng di chuyển xuống (hàng giảm)
                    else:
                        forward_bonus = (row - 1) * 0.1  # Đen di chuyển lên (hàng tăng)
                    bonus += forward_bonus

    return bonus


def evaluateMobility(gs):
    """
    Đếm các nước đi hợp lệ cho bên hiện tại.
    Nhiều nước đi hơn = linh hoạt hơn = tốt hơn
    (Nhưng có giới hạn để tránh tính toán quá nhiều)
    """
    # Heuristic đơn giản: đếm các quân cờ có nước đi khả dụng
    # Không tạo toàn bộ nước đi ở đây vì nó tốn kém
    mobility = 0
    own_color = "w" if gs.whiteToMove else "b"

    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square != "--" and square[0] == own_color:
                piece = square[1]
                # Các quân cờ thường có thể di chuyển sẽ nhận được một khoản thưởng nhỏ
                # (trừ tốt ở hàng 1/8 và các quân cờ bị bẫy)
                if piece not in ["K"]:  # Vua luôn có nước đi
                    mobility += 0.1

    # Chuẩn hóa điểm di động (ước tính sơ bộ)
    return mobility * 0.2
