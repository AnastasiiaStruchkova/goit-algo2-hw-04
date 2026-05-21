"""
Завдання 2. Розширення функціоналу префіксного дерева
"""

from trie import Trie


class Homework(Trie):

    def count_words_with_suffix(self, pattern) -> int:
        """
        Повертає кількість слів у Trie, що закінчуються на pattern.
        Враховує регістр. Повертає 0, якщо таких слів немає.

        Args:
            pattern: рядок-суфікс для пошуку

        Returns:
            int — кількість слів із заданим суфіксом

        Raises:
            TypeError: якщо pattern не є рядком
        """
        if not isinstance(pattern, str):
            raise TypeError(
                f"Illegal argument: pattern = {pattern} must be a string"
            )
        if not pattern:
            return 0

        count = 0
        for word in self.keys():
            if word.endswith(pattern):
                count += 1
        return count

    def has_prefix(self, prefix) -> bool:
        """
        Повертає True, якщо у Trie є хоча б одне слово із заданим префіксом.
        Враховує регістр.

        Args:
            prefix: рядок-префікс для перевірки

        Returns:
            bool

        Raises:
            TypeError: якщо prefix не є рядком
        """
        if not isinstance(prefix, str):
            raise TypeError(
                f"Illegal argument: prefix = {prefix} must be a string"
            )
        if not prefix:
            return False

        node = self.root
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # count_words_with_suffix
    assert trie.count_words_with_suffix("e")   == 1, "apple"
    assert trie.count_words_with_suffix("ion") == 1, "application"
    assert trie.count_words_with_suffix("a")   == 1, "banana"
    assert trie.count_words_with_suffix("at")  == 1, "cat"
    # Суфікс не знайдено
    assert trie.count_words_with_suffix("xyz") == 0
    # Регістр враховується
    assert trie.count_words_with_suffix("E")   == 0

    # has_prefix
    assert trie.has_prefix("app") is True,  "apple, application"
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True,  "banana"
    assert trie.has_prefix("ca")  is True,  "cat"
    # Регістр враховується
    assert trie.has_prefix("App") is False
    assert trie.has_prefix("CA")  is False

    # Некоректні вхідні дані
    try:
        trie.count_words_with_suffix(123)
        assert False, "має кинути TypeError"
    except TypeError:
        pass

    try:
        trie.has_prefix(None)
        assert False, "має кинути TypeError"
    except TypeError:
        pass

    # Порожній рядок → 0 / False
    assert trie.count_words_with_suffix("") == 0
    assert trie.has_prefix("") is False

    print("Всі тести пройшли успішно ✓")
