use super::*;

impl Game<'_> {
    /// A server player pressed Take Book, before the menu removes it.
    pub(in crate::game) fn native_player_take_lectern_book_pre(
        &mut self,
        player: PlayerRef,
        lectern: BlockEntityRef,
        book: &ItemStack,
        canceled: &mut bool,
    ) {
        self.fire_player_take_lectern_book_pre(player, lectern, book, canceled);
    }
}
