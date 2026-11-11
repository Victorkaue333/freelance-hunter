const API=process.env.NEXT_PUBLIC_API_URL??"http://127.0.0.1:8000/api/v1";
export type Opportunity={id:string;title:string;url:string;description:string;score:number;score_reasons:string;technologies:string;budget:string|null;hiring_status:"hiring"|"review"|"not_hiring";contact_status:"free"|"paid"|"unverified";remote_status:string;country:string|null;published_at:string|null;collected_at:string;favorite:boolean;dismissed:boolean;notes:string;source_id:string};
export type Source={id:string;name:string;url:string;kind:"rss"|"html"|"reddit";enabled:boolean};
export type Run={id:string;status:string;started_at:string;finished_at:string|null;found:number;added:number;errors:string};
export type Application={id:string;opportunity_id:string;status:string;amount:number|null;notes:string;updated_at:string};
export type Profile={technologies:string[];countries:string[];cv_chars:number;updated_at:string};
export type ProfileSaved=Profile&{rescored:number};
export type CvResult={detected:string[];chars:number};
export type ProfileOptions={technologies:string[];countries:string[]};
export type Stats={total:number;hiring:number;favorites:number;sources:number;applications:number};
async function parse<T>(r:Response):Promise<T>{if(!r.ok){let reason=`Erro HTTP ${r.status}`;try{const body=await r.json();reason=typeof body.detail==="string"?body.detail:reason}catch{}throw new Error(reason)}return r.json() as Promise<T>}
export async function api<T>(path:string,init?:RequestInit):Promise<T>{return parse<T>(await fetch(API+path,{...init,cache:"no-store",headers:{"Content-Type":"application/json",...init?.headers}}))}
// Sem Content-Type: o navegador define multipart/form-data com o boundary.
export async function upload<T>(path:string,body:FormData):Promise<T>{return parse<T>(await fetch(API+path,{method:"POST",body,cache:"no-store"}))}
export function exportUrl(){return API+"/exports/opportunities.csv"}
