from datasets import load_dataset
import random
from typing import Dict
from uuid import uuid4


class MedMCQAService:
    """
    Minimal service:
    - Load the MedMCQA dataset (train split) once at startup
    - Provide:
        * random_item() -> a random question
        * get_by_public_or_numeric_id(id) -> question by UUID or numeric index
    """

    def __init__(self, split: str = 'train'):
        self.ds = load_dataset('openlifescienceai/medmcqa', split=split)

        # Ensure each row has a string id (fallback to its index)
        for i in range(len(self.ds)):
            if 'id' not in self.ds[i]:
                self.ds[i]['id'] = str(i)

        # UUID -> dataset index map (in-memory)
        self.public_to_idx: Dict[str, int] = {}

    def _shape_item(self, item) -> Dict:
        """Normalize dataset fields into the shape our API returns."""
        # Build options from lettered fields present in MedMCQA
        if "options" in item and item["options"]:
            options = list(item["options"])
        else:
            options = [
                item.get("opa", ""),
                item.get("opb", ""),
                item.get("opc", ""),
                item.get("opd", ""),
            ]

        # 2) Resolve correct option index
        cop = item.get("cop", None)
        correct_index = 0  # default, will be overridden if we can parse

        if cop is not None:
            # Try integer-like cop (e.g., 0..3 or 1..4 as str or int)
            try:
                correct_index = int(cop)
            except (TypeError, ValueError):
                # Not an int -> maybe a letter a/b/c/d
                letter = str(cop).strip().lower()
                letter_to_index = {"a": 0, "b": 1, "c": 2, "d": 3}
                if letter in letter_to_index:
                    correct_index = letter_to_index[letter]
                else:
                    # As a last resort, try matching text if dataset has 'answer'/'ans'
                    ans_text = item.get("answer") or item.get(
                        "ans") or item.get("exp_ans")
                    if ans_text and ans_text in options:
                        correct_index = options.index(ans_text)
                    # else keep default 0

        # Clamp index to valid range just in case
        if not (0 <= correct_index < len(options)):
            correct_index = 0

        return {
            "id": str(item.get("id")),
            "question": item["question"],
            "options": options,
            "correct_option": correct_index,
            "explanation": item.get("exp", ""),
        }

    def random_item(self) -> Dict:
        idx = random.randrange(len(self.ds))
        public_id = str(uuid4())
        self.public_to_idx[public_id] = idx

        shaped = self._shape_item(self.ds[idx])
        # Return UUID as the public id to the client
        shaped['id'] = public_id
        return shaped

    def get_by_public_or_numeric_id(self, id_: str) -> Dict:
        # 1) UUID path
        if id_ in self.public_to_idx:
            idx = self.public_to_idx[id_]
            return self._shape_item(self.ds[idx])

        # 2) Numeric index path
        try:
            idx = int(id_)
            return self._shape_item(self.ds[idx])
        except (TypeError, ValueError, IndexError):
            pass

        # 3) Original dataset id path (string)
        for i in range(len(self.ds)):
            if str(self.ds[i].get('id')) == str(id_):
                return self._shape_item(self.ds[i])

        raise KeyError(f'No item found for id={id_!r}')
