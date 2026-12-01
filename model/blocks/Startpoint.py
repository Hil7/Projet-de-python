from model.blocks.block import Block


class StartingBlock(Block):

    def __init__(self, col, row, player_id,angle=0):
        super().__init__(col, row)
        self.player_id = player_id
        self.angle=angle