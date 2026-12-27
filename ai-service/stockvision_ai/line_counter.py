from dataclasses import dataclass
from math import hypot

Point = tuple[float, float]


@dataclass
class _Track:
    side: int
    position: Point
    last_seen: int


class LineCounter:
    """Reports when a tracked object crosses a virtual line.

    Walking from the line's start to its end on screen, going from the left-hand side to the
    right-hand side is INBOUND. For a line drawn top to bottom that means moving right to left.
    `reverse` swaps the two.

    An object only changes side once it is `margin` away from the line, so a box that shakes on
    the line is not counted again and again. All coordinates are fractions of the frame.
    """

    def __init__(self, start: Point, end: Point, *, reverse=False, margin=0.02, forget_after=300):
        self.start = start
        self.end = end
        self.reverse = reverse
        self.margin = margin
        self.forget_after = forget_after  # frames
        self._length = hypot(end[0] - start[0], end[1] - start[1])
        if self._length == 0:
            raise ValueError("The line needs two different points")
        self._tracks: dict[int, _Track] = {}
        self._frame = 0

    def update(self, positions: dict[int, Point]) -> list[tuple[int, str]]:
        """Take one frame's {track_id: centre} and return [(track_id, event_type)]."""
        self._frame += 1
        crossings = []
        for track_id, position in positions.items():
            distance = self._distance(position)
            track = self._tracks.get(track_id)
            if abs(distance) < self.margin:
                if track:
                    track.last_seen = self._frame
                continue

            side = 1 if distance > 0 else -1
            if track and track.side != side and self._within_line(track.position, position):
                inbound = (side > 0) != self.reverse
                crossings.append((track_id, "INBOUND" if inbound else "OUTBOUND"))
            self._tracks[track_id] = _Track(side, position, self._frame)

        self._tracks = {
            track_id: track
            for track_id, track in self._tracks.items()
            if self._frame - track.last_seen <= self.forget_after
        }
        return crossings

    def _distance(self, point: Point) -> float:
        """Signed distance to the infinite line."""
        (x1, y1), (x2, y2), (x, y) = self.start, self.end, point
        return ((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / self._length

    def _within_line(self, before: Point, after: Point) -> bool:
        """Whether the path crossed between the line's two ends, not past them."""
        d1, d2 = self._distance(before), self._distance(after)
        t = d1 / (d1 - d2)
        x = before[0] + t * (after[0] - before[0])
        y = before[1] + t * (after[1] - before[1])
        dx, dy = self.end[0] - self.start[0], self.end[1] - self.start[1]
        along = ((x - self.start[0]) * dx + (y - self.start[1]) * dy) / self._length**2
        return 0 <= along <= 1
