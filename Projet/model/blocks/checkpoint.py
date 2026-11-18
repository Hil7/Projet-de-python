from model.blocks.block import Block

class Checkpoint(Block):

    def __init__(self, col, row, checkpoint_id):
        super().__init__(col, row)
        self.checkpoint_id = checkpoint_id