import { Button } from "@/components/ui/button";

export function Pagination({ page, hasNext, hasPrevious, onPage }: { page: number; hasNext: boolean; hasPrevious: boolean; onPage: (page: number) => void }) {
  return (
    <nav className="flex items-center justify-between gap-3" aria-label="Pagination">
      <Button variant="outline" size="sm" disabled={!hasPrevious} onClick={() => onPage(page - 1)}>Previous</Button>
      <span className="text-sm text-muted-foreground">Page {page}</span>
      <Button variant="outline" size="sm" disabled={!hasNext} onClick={() => onPage(page + 1)}>Next</Button>
    </nav>
  );
}
