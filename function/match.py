## 对给定的直播源和模板中所需频道进行匹配，筛选出所需频道

from collections import OrderedDict
from fetch import readin_required_chs
import logging
logger = logging.getLogger(__name__)


def match_chs(chs_dict): # 将获取到的直播源字典传参
    r_chs_dict = readin_required_chs() # 导入所需频道
    matched_chs_dict = OrderedDict()
    chs_count = 0
    urls_count = 0

    logger.info('—' * 100)
    logger.info('【开始匹配模板频道】'.center(100))

    for cate_n, names_n in r_chs_dict.items():
        if cate_n not in matched_chs_dict:
            matched_chs_dict[cate_n] = OrderedDict()
        for name_n in names_n:
            for cate_f, vls_f in chs_dict.items():
                for name_f, urls_f in vls_f.items():
                    n = len(urls_f)
                    if name_f == name_n:
                        if name_n not in matched_chs_dict[cate_n]:
                            matched_chs_dict[cate_n][name_n] = []
                            # logger.info(f'已匹配到【{name_n}】')
                            chs_count += 1
                            matched_chs_dict[cate_n][name_n].extend(urls_f)
                            urls_count += n
                        else:
                            matched_chs_dict[cate_n][name_n].extend(urls_f)
                            urls_count += n
    logger.info(f'共匹配到模板给定频道 {chs_count} 个、url直播地址 {urls_count} 个'.center(100))

    return matched_chs_dict

