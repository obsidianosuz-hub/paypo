<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class SockProduct extends Model
{
    use HasFactory;

    protected $fillable = [
        'category_id',
        'name',
        'article_code',
        'size',
        'pairs_per_pack',
        'stock_packs',
        'stock_pairs',
        'min_stock_packs',
        'price_per_pack',
        'price_per_pair'
    ];

    public function category()
    {
        return $this->belongsTo(SockCategory::class, 'category_id');
    }

    public function scopeLowStock($query)
    {
        return $query->whereColumn('stock_packs', '<=', 'min_stock_packs');
    }
}
